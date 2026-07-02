"""Redis-cached facade over the CoinGecko client.

Fresh prices are cached with a short TTL; a longer-lived "stale" copy is
kept purely as a fallback source when CoinGecko itself is unreachable, so
one flaky upstream call doesn't zero out an entire evaluation cycle.
"""

from __future__ import annotations

from decimal import Decimal

from app.clients.coingecko_client import CoinGeckoClient, CoinGeckoClientError
from app.config import get_settings
from app.core.logger import logger
from app.db.redis import get_redis_client

_settings = get_settings()

_PRICE_KEY_PREFIX = "price"
_STALE_SUFFIX = ":stale"
_STALE_TTL_MULTIPLIER = 30


class PriceService:
    """Cache-first price lookups with a stale-if-error fallback path."""

    def __init__(self, client: CoinGeckoClient | None = None) -> None:
        self._client = client or CoinGeckoClient()
        self._redis = get_redis_client()

    async def get_prices(self, symbols: list[str]) -> dict[str, Decimal]:
        if not symbols:
            return {}

        cached_prices, missing_symbols = await self._read_cache(symbols)
        if not missing_symbols:
            return cached_prices

        try:
            fresh_prices = await self._client.fetch_prices(missing_symbols)
        except CoinGeckoClientError as exc:
            logger.warning(f"Falling back to stale cache after CoinGecko failure: {exc}")
            stale_prices = await self._read_stale_cache(missing_symbols)
            return {**cached_prices, **stale_prices}

        await self._write_cache(fresh_prices)
        return {**cached_prices, **fresh_prices}

    async def _read_cache(self, symbols: list[str]) -> tuple[dict[str, Decimal], list[str]]:
        found: dict[str, Decimal] = {}
        missing: list[str] = []
        for symbol in symbols:
            raw = await self._redis.get(f"{_PRICE_KEY_PREFIX}:{symbol}")
            if raw is None:
                missing.append(symbol)
            else:
                found[symbol] = Decimal(raw)
        return found, missing

    async def _read_stale_cache(self, symbols: list[str]) -> dict[str, Decimal]:
        found: dict[str, Decimal] = {}
        for symbol in symbols:
            raw = await self._redis.get(f"{_PRICE_KEY_PREFIX}:{symbol}{_STALE_SUFFIX}")
            if raw is not None:
                found[symbol] = Decimal(raw)
        return found

    async def _write_cache(self, prices: dict[str, Decimal]) -> None:
        for symbol, price in prices.items():
            price_str = str(price)
            await self._redis.set(
                f"{_PRICE_KEY_PREFIX}:{symbol}", price_str, ex=_settings.PRICE_CACHE_TTL_SECONDS
            )
            await self._redis.set(
                f"{_PRICE_KEY_PREFIX}:{symbol}{_STALE_SUFFIX}",
                price_str,
                ex=_settings.PRICE_CACHE_TTL_SECONDS * _STALE_TTL_MULTIPLIER,
            )