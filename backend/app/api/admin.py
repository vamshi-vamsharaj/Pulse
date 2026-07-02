"""Admin-only endpoints. Every route requires the ``admin`` role."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import RequireAdmin
from app.db.session import get_db
from app.models.enums import AlertStatus
from app.schemas.admin import AdminStatsResponse, AdminUserResponse
from app.schemas.alert import AlertFilterParams, AlertResponse
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/users",
    response_model=PaginatedResponse[AdminUserResponse],
    summary="List all users (admin only)",
)
async def list_users(
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[AdminUserResponse]:
    service = AdminService(db)
    users, total = await service.list_users(offset=(page - 1) * page_size, limit=page_size)
    total_pages = max(1, (total + page_size - 1) // page_size)
    return PaginatedResponse(
        message="Users retrieved successfully.",
        data=[AdminUserResponse.model_validate(u) for u in users],
        meta=PaginationMeta(page=page, page_size=page_size, total=total, total_pages=total_pages),
    )


@router.patch(
    "/users/{user_id}/deactivate",
    response_model=ResponseEnvelope[AdminUserResponse],
    summary="Deactivate a user account (admin only)",
)
async def deactivate_user(
    user_id: uuid.UUID,
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[AdminUserResponse]:
    service = AdminService(db)
    user = await service.deactivate_user(user_id=user_id)
    return ResponseEnvelope(
        message="User deactivated successfully.", data=AdminUserResponse.model_validate(user)
    )


@router.get(
    "/alerts",
    response_model=PaginatedResponse[AlertResponse],
    summary="List all alerts across all users (admin only)",
)
async def list_all_alerts(
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: Annotated[AlertStatus | None, Query(alias="status")] = None,
    asset_symbol: Annotated[str | None, Query()] = None,
    sort: Annotated[str, Query()] = "-created_at",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[AlertResponse]:
    filters = AlertFilterParams(status=status_filter, asset_symbol=asset_symbol, sort=sort)
    service = AdminService(db)
    alerts, total = await service.list_all_alerts(
        filters=filters, offset=(page - 1) * page_size, limit=page_size
    )
    total_pages = max(1, (total + page_size - 1) // page_size)
    return PaginatedResponse(
        message="Alerts retrieved successfully.",
        data=[AlertResponse.model_validate(a) for a in alerts],
        meta=PaginationMeta(page=page, page_size=page_size, total=total, total_pages=total_pages),
    )


@router.get(
    "/stats",
    response_model=ResponseEnvelope[AdminStatsResponse],
    summary="System-wide statistics (admin only)",
)
async def get_stats(
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[AdminStatsResponse]:
    service = AdminService(db)
    stats = await service.get_stats()
    return ResponseEnvelope(message="Stats retrieved successfully.", data=stats)