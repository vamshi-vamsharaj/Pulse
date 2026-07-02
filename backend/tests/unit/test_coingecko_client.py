"""Unit tests for the CoinGecko client: retries, timeouts, and circuit breaker."""

from __future__ import annotations

from decimal import Decimal
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.clients.coingecko_client import CoinGeckoClient, CoinGeckoClientError


def _make_response(status_code: int, json_body: dict | None = None) -> httpx.Response:
    request = httpx.Request("GET", "https://api.coingecko.com/api/v3/simple/price")
    return httpx.Response(status_code=status_code, json=json_body or {}, request=request)


@pytest.mark.asyncio
async def test_fetch_prices_returns_parsed_prices_on_success() -> None:
    client = CoinGeckoClient()
    success_response = _make_response(200, {"bitcoin": {"usd": 65000.5}})

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(return_value=success_response)):
        prices = await client.fetch_prices(["BTC"])

    assert prices == {"BTC": Decimal("65000.5")}


@pytest.mark.asyncio
async def test_fetch_prices_retries_on_5xx_then_succeeds() -> None:
    client = CoinGeckoClient()
    responses = [_make_response(503), _make_response(200, {"bitcoin": {"usd": 100}})]

    with patch.object(httpx.AsyncClient, "get", new=AsyncMock(side_effect=responses)):
        prices = await client.fetch_prices(["BTC"])

    assert prices == {"BTC": Decimal("100")}


@pytest.mark.asyncio
async def test_fetch_prices_does_not_retry_on_4xx() -> None:
    client = CoinGeckoClient()
    mock_get = AsyncMock(return_value=_make_response(400))

    with patch.object(httpx.AsyncClient, "get", new=mock_get):
        with pytest.raises(CoinGeckoClientError):
            await client.fetch_prices(["BTC"])

    assert mock_get.call_count == 1


@pytest.mark.asyncio
async def test_fetch_prices_raises_after_exhausting_retries() -> None:
    client = CoinGeckoClient()
    mock_get = AsyncMock(return_value=_make_response(503))

    with patch.object(httpx.AsyncClient, "get", new=mock_get):
        with pytest.raises(CoinGeckoClientError):
            await client.fetch_prices(["BTC"])

    assert mock_get.call_count == client._max_retries


@pytest.mark.asyncio
async def test_circuit_breaker_opens_after_threshold_and_short_circuits() -> None:
    client = CoinGeckoClient()
    client._failure_threshold = 2
    mock_get = AsyncMock(return_value=_make_response(503))

    with patch.object(httpx.AsyncClient, "get", new=mock_get):
        with pytest.raises(CoinGeckoClientError):
            await client.fetch_prices(["BTC"])

    assert client._circuit_is_open() is True

    # A second call should short-circuit without hitting the network at all.
    call_count_before = mock_get.call_count
    with pytest.raises(CoinGeckoClientError):
        await client.fetch_prices(["BTC"])
    assert mock_get.call_count == call_count_before


@pytest.mark.asyncio
async def test_fetch_prices_with_empty_symbols_returns_empty_dict() -> None:
    client = CoinGeckoClient()
    assert await client.fetch_prices([]) == {}


@pytest.mark.asyncio
async def test_fetch_prices_ignores_unknown_symbols() -> None:
    client = CoinGeckoClient()
    assert await client.fetch_prices(["NOT_A_REAL_SYMBOL"]) == {}