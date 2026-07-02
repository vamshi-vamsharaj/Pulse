"""Alert CRUD endpoints — every route is scoped to the caller's own alerts."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.session import get_db
from app.models.enums import AlertStatus
from app.schemas.alert import AlertCreate, AlertFilterParams, AlertResponse, AlertUpdate
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.schemas.trigger_event import TriggerEventResponse
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.post(
    "",
    response_model=ResponseEnvelope[AlertResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new market alert",
)
async def create_alert(
    payload: AlertCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[AlertResponse]:
    service = AlertService(db)
    alert = await service.create_alert(user_id=current_user.id, payload=payload)
    return ResponseEnvelope(
        message="Alert created successfully.", data=AlertResponse.model_validate(alert)
    )


@router.get(
    "",
    response_model=PaginatedResponse[AlertResponse],
    summary="List your own alerts, paginated and filterable",
)
async def list_alerts(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: Annotated[AlertStatus | None, Query(alias="status")] = None,
    asset_symbol: Annotated[str | None, Query()] = None,
    sort: Annotated[str, Query()] = "-created_at",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[AlertResponse]:
    filters = AlertFilterParams(status=status_filter, asset_symbol=asset_symbol, sort=sort)
    service = AlertService(db)
    alerts, total = await service.list_alerts_for_user(
        user_id=current_user.id,
        filters=filters,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
    total_pages = max(1, (total + page_size - 1) // page_size)
    return PaginatedResponse(
        message="Alerts retrieved successfully.",
        data=[AlertResponse.model_validate(a) for a in alerts],
        meta=PaginationMeta(page=page, page_size=page_size, total=total, total_pages=total_pages),
    )


@router.get(
    "/{alert_id}",
    response_model=ResponseEnvelope[AlertResponse],
    summary="Get a single alert you own",
)
async def get_alert(
    alert_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[AlertResponse]:
    service = AlertService(db)
    alert = await service.get_owned_alert(alert_id=alert_id, user_id=current_user.id)
    return ResponseEnvelope(
        message="Alert retrieved successfully.", data=AlertResponse.model_validate(alert)
    )


@router.patch(
    "/{alert_id}",
    response_model=ResponseEnvelope[AlertResponse],
    summary="Update an active alert you own",
)
async def update_alert(
    alert_id: uuid.UUID,
    payload: AlertUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[AlertResponse]:
    service = AlertService(db)
    alert = await service.update_alert(
        alert_id=alert_id, user_id=current_user.id, payload=payload
    )
    return ResponseEnvelope(
        message="Alert updated successfully.", data=AlertResponse.model_validate(alert)
    )


@router.delete(
    "/{alert_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancel (soft-delete) an alert you own",
)
async def cancel_alert(
    alert_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    service = AlertService(db)
    await service.cancel_alert(alert_id=alert_id, user_id=current_user.id)


@router.get(
    "/{alert_id}/events",
    response_model=ResponseEnvelope[list[TriggerEventResponse]],
    summary="Get the trigger history for an alert you own",
)
async def get_alert_events(
    alert_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResponseEnvelope[list[TriggerEventResponse]]:
    service = AlertService(db)
    events = await service.get_trigger_history(alert_id=alert_id, user_id=current_user.id)
    return ResponseEnvelope(
        message="Trigger history retrieved successfully.",
        data=[TriggerEventResponse.model_validate(e) for e in events],
    )