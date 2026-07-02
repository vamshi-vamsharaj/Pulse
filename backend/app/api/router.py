"""Top-level API router.

Aggregates all versioned sub-routers.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api.admin import router as admin_router
from app.api.alerts import router as alerts_router
from app.api.auth import router as auth_router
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


api_router.include_router(auth_router)
api_router.include_router(alerts_router)
api_router.include_router(admin_router)