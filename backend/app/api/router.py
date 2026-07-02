"""Top-level API router.

Aggregates all versioned sub-routers. Authentication, alerts, and admin
routers are included here as they are implemented in later batches — for
now this exposes only the health check.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings

_settings = get_settings()

api_router = APIRouter()


@api_router.get("/health", tags=["Health"], summary="Liveness check")
async def health_check() -> dict:
    """Report that the process is up and able to serve requests."""
    return {
        "success": True,
        "message": "Service is healthy.",
        "data": {"status": "ok", "environment": _settings.APP_ENV},
    }