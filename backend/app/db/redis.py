"""Async Redis client factory."""

from __future__ import annotations

from functools import lru_cache

from redis.asyncio import Redis

from app.config import get_settings


@lru_cache
def get_redis_client() -> Redis:
    """Return a process-wide, lazily-connected async Redis client.

    ``redis.asyncio.Redis`` manages its own connection pool internally, so a
    single cached instance is safe to share across every request and the
    background worker alike.
    """
    settings = get_settings()
    return Redis.from_url(settings.REDIS_URL, decode_responses=True)