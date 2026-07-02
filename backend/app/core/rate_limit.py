"""Redis-backed rate limiting."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from starlette.requests import Request

from app.config import get_settings
from app.core.exceptions import RateLimitException
from app.db.redis import get_redis_client

_settings = get_settings()


def build_rate_limiter(
    key_prefix: str, max_attempts: int, window_seconds: int
) -> Callable[[Request], Awaitable[None]]:
    """Build a fixed-window, Redis-backed rate limiter keyed by client IP.

    Returned as a plain async closure rather than a class instance: FastAPI's
    dependency injection reliably special-cases a ``Request``-typed parameter
    on a plain function, which is the pattern used here for parameterized,
    reusable rate limiters (e.g. a stricter one for ``/auth/login``).

    A fixed window is a deliberate simplification over a sliding window: one
    Redis round trip per request (``INCR`` + a first-hit ``EXPIRE``) instead
    of a sorted-set scan, which is the right tradeoff for a single endpoint
    under a 3-day scope.
    """

    async def _rate_limiter(request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        key = f"{key_prefix}:{client_ip}"

        redis_client = get_redis_client()
        current_count = await redis_client.incr(key)
        if current_count == 1:
            await redis_client.expire(key, window_seconds)

        if current_count > max_attempts:
            raise RateLimitException(
                f"Too many requests. Try again in {window_seconds} seconds."
            )

    return _rate_limiter


login_rate_limiter = build_rate_limiter(
    key_prefix="ratelimit:auth:login",
    max_attempts=_settings.RATE_LIMIT_LOGIN_MAX_ATTEMPTS,
    window_seconds=_settings.RATE_LIMIT_LOGIN_WINDOW_SECONDS,
)