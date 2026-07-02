"""Shared pytest fixtures.

Sets test-specific environment variables *before* importing any app module,
since ``app.config.get_settings`` is process-cached via ``lru_cache``.
"""

from __future__ import annotations

import os
import uuid
from collections.abc import AsyncIterator
from typing import Any

os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://pulse:pulse@localhost:5432/pulse_test"
)
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-do-not-use-in-production")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
os.environ.setdefault("APP_ENV", "test")

import pytest
import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.db import session as db_session_module
from app.db.redis import get_redis_client
from app.main import app
from app.models import Base  # noqa: F401  (registers all models on Base.metadata)

_settings = get_settings()


@pytest_asyncio.fixture(scope="session")
async def test_engine() -> AsyncIterator[Any]:
    """Create a fresh schema once per test session, drop it at the end."""
    engine = create_async_engine(_settings.DATABASE_URL, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine: Any) -> AsyncIterator[AsyncSession]:
    """Yield a session bound to a connection whose outer transaction is
    rolled back at teardown, so each test starts from a clean slate without
    paying to recreate the schema every time."""
    connection = await test_engine.connect()
    transaction = await connection.begin()
    session_factory = async_sessionmaker(bind=connection, expire_on_commit=False)
    session = session_factory()

    yield session

    await session.close()
    await transaction.rollback()
    await connection.close()


@pytest_asyncio.fixture(autouse=True)
async def _override_db_dependency(db_session: AsyncSession) -> AsyncIterator[None]:
    async def _get_test_db() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[db_session_module.get_db] = _get_test_db
    yield
    app.dependency_overrides.pop(db_session_module.get_db, None)


@pytest_asyncio.fixture(autouse=True)
async def _flush_redis() -> AsyncIterator[None]:
    client = get_redis_client()
    await client.flushdb()
    yield
    await client.flushdb()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
            yield ac


@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict[str, str]:
    email = f"user-{uuid.uuid4().hex[:10]}@example.com"
    password = "StrongPass1"
    response = await client.post(
        "/api/v1/auth/register", json={"email": email, "password": password}
    )
    assert response.status_code == 201
    return {"email": email, "password": password}


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient, registered_user: dict[str, str]) -> dict[str, str]:
    response = await client.post("/api/v1/auth/login", json=registered_user)
    assert response.status_code == 200
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def make_prices():
    """Factory returning a ``{symbol: Decimal}`` dict — used to mock CoinGecko."""

    def _factory(**symbol_to_price: str) -> dict[str, Any]:
        from decimal import Decimal

        return {symbol: Decimal(price) for symbol, price in symbol_to_price.items()}

    return _factory