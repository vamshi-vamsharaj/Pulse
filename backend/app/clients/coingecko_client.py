"""HTTP client for CoinGecko's public price feed.

Wraps every call with explicit connect/read timeouts, exponential-backoff
retries on 5xx/network errors only (never on 4xx — a bad request fails
identically every time), and a lightweight manual circuit breaker so a
prolonged outage doesn't turn every evaluation cycle into a slow, doomed
retry storm.
"""

from __future__ import annotations

import asyncio
import time
from decimal import Decimal

import httpx

from app.config import get_settings
from app.core.logger import logger

_settings = get_settings()

SYMBOL_TO_COINGECKO_ID: dict[str, str] = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "BNB": "binancecoin",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "MATIC": "matic-network",
    "DOT": "polkadot",
    "LTC": "litecoin",
}

_COINGECKO_ID_TO_SYMBOL: dict[str, str] = {v: k for k, v in SYMBOL_TO_COINGECKO_ID.items()}


class CoinGeckoClientError(Exception):
    """Raised when a price cannot be obtained after all retries/fallbacks."""


class CoinGeckoClient:
    """Fetches USD prices from CoinGecko's ``/simple/price`` public endpoint."""

    def __init__(self) -> None:
        self._base_url = _settings.COINGECKO_BASE_URL
        self._timeout = httpx.Timeout(
            connect=_settings.COINGECKO_TIMEOUT_CONNECT_SECONDS,
            read=_settings.COINGECKO_TIMEOUT_READ_SECONDS,
            write=_settings.COINGECKO_TIMEOUT_READ_SECONDS,
            pool=_settings.COINGECKO_TIMEOUT_CONNECT_SECONDS,
        )
        self._max_retries = _settings.COINGECKO_MAX_RETRIES
        self._failure_threshold = _settings.CIRCUIT_BREAKER_FAILURE_THRESHOLD
        self._reset_seconds = _settings.CIRCUIT_BREAKER_RESET_SECONDS

        self._consecutive_failures = 0
        self._circuit_opened_at: float | None = None

    def _circuit_is_open(self) -> bool:
        if self._circuit_opened_at is None:
            return False
        if time.monotonic() - self._circuit_opened_at >= self._reset_seconds:
            # Reset window elapsed — allow the next call through as a probe.
            self._circuit_opened_at = None
            self._consecutive_failures = 0
            return False
        return True

    def _record_failure(self) -> None:
        self._consecutive_failures += 1
        if self._consecutive_failures >= self._failure_threshold and self._circuit_opened_at is None:
            self._circuit_opened_at = time.monotonic()
            logger.warning(
                f"CoinGecko circuit breaker opened after {self._consecutive_failures} "
                f"consecutive failures; skipping calls for {self._reset_seconds}s."
            )

    def _record_success(self) -> None:
        self._consecutive_failures = 0
        self._circuit_opened_at = None

    async def fetch_prices(self, symbols: list[str]) -> dict[str, Decimal]:
        """Fetch current USD prices for the given asset symbols.

        Raises:
            CoinGeckoClientError: If the circuit breaker is open, the
                request is rejected outright (4xx), or every retry attempt
                is exhausted.
        """
        if not symbols:
            return {}

        if self._circuit_is_open():
            raise CoinGeckoClientError("CoinGecko circuit breaker is open.")

        coingecko_ids = sorted(
            {SYMBOL_TO_COINGECKO_ID[s] for s in symbols if s in SYMBOL_TO_COINGECKO_ID}
        )
        if not coingecko_ids:
            return {}

        params = {"ids": ",".join(coingecko_ids), "vs_currencies": "usd"}
        last_error: Exception | None = None

        async with httpx.AsyncClient(base_url=self._base_url, timeout=self._timeout) as client:
            for attempt in range(1, self._max_retries + 1):
                try:
                    response = await client.get("/simple/price", params=params)
                except (httpx.TimeoutException, httpx.NetworkError) as exc:
                    last_error = exc
                    logger.warning(f"CoinGecko request attempt {attempt} failed: {exc}")
                    await self._backoff(attempt)
                    continue

                if response.status_code >= 500:
                    last_error = CoinGeckoClientError(
                        f"CoinGecko returned status {response.status_code}."
                    )
                    logger.warning(
                        f"CoinGecko request attempt {attempt} got status {response.status_code}."
                    )
                    await self._backoff(attempt)
                    continue

                if response.status_code >= 400:
                    self._record_failure()
                    raise CoinGeckoClientError(
                        f"CoinGecko rejected the request with status {response.status_code}."
                    )

                self._record_success()
                return self._parse_response(response.json())

        self._record_failure()
        raise CoinGeckoClientError(
            f"CoinGecko request failed after {self._max_retries} attempts: {last_error}"
        )

    @staticmethod
    async def _backoff(attempt: int) -> None:
        await asyncio.sleep(min(2 ** (attempt - 1) * 0.5, 4.0))

    @staticmethod
    def _parse_response(payload: dict) -> dict[str, Decimal]:
        prices: dict[str, Decimal] = {}
        for coingecko_id, values in payload.items():
            symbol = _COINGECKO_ID_TO_SYMBOL.get(coingecko_id)
            usd_price = values.get("usd") if isinstance(values, dict) else None
            if symbol and usd_price is not None:
                prices[symbol] = Decimal(str(usd_price))
        return prices