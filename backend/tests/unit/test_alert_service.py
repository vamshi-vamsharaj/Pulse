"""Unit tests for AlertService business rules, hitting the real test DB."""

from __future__ import annotations

from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException, ValidationException
from app.models.enums import AlertCondition, AlertStatus
from app.repositories.user_repository import UserRepository
from app.schemas.alert import AlertCreate, AlertUpdate
from app.services.alert_service import AlertService


async def _create_user(db_session: AsyncSession, email: str = "owner@example.com"):
    return await UserRepository(db_session).create(email=email, plain_password="StrongPass1")


@pytest.mark.asyncio
async def test_create_alert_succeeds_within_limit(db_session: AsyncSession) -> None:
    user = await _create_user(db_session)
    service = AlertService(db_session)

    alert = await service.create_alert(
        user_id=user.id,
        payload=AlertCreate(
            asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("50000")
        ),
    )

    assert alert.user_id == user.id
    assert alert.status == AlertStatus.ACTIVE
    assert alert.asset_symbol == "BTC"


@pytest.mark.asyncio
async def test_create_alert_enforces_active_alert_limit(db_session: AsyncSession) -> None:
    user = await _create_user(db_session)
    service = AlertService(db_session)

    from app.config import get_settings

    max_alerts = get_settings().ALERT_MAX_ACTIVE_PER_USER
    for _ in range(max_alerts):
        await service.create_alert(
            user_id=user.id,
            payload=AlertCreate(
                asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("1")
            ),
        )

    with pytest.raises(ValidationException):
        await service.create_alert(
            user_id=user.id,
            payload=AlertCreate(
                asset_symbol="ETH", condition=AlertCondition.ABOVE, target_value=Decimal("1")
            ),
        )


@pytest.mark.asyncio
async def test_get_owned_alert_raises_not_found_for_other_users_alert(
    db_session: AsyncSession,
) -> None:
    owner = await _create_user(db_session, email="owner2@example.com")
    stranger = await _create_user(db_session, email="stranger@example.com")
    service = AlertService(db_session)

    alert = await service.create_alert(
        user_id=owner.id,
        payload=AlertCreate(
            asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("1")
        ),
    )

    with pytest.raises(NotFoundException):
        await service.get_owned_alert(alert_id=alert.id, user_id=stranger.id)


@pytest.mark.asyncio
async def test_update_alert_rejects_non_active_alert(db_session: AsyncSession) -> None:
    user = await _create_user(db_session, email="owner3@example.com")
    service = AlertService(db_session)

    alert = await service.create_alert(
        user_id=user.id,
        payload=AlertCreate(
            asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("1")
        ),
    )
    await service.mark_triggered(alert=alert, price=Decimal("2"))

    with pytest.raises(ValidationException):
        await service.update_alert(
            alert_id=alert.id,
            user_id=user.id,
            payload=AlertUpdate(target_value=Decimal("5")),
        )


@pytest.mark.asyncio
async def test_cancel_alert_soft_deletes_and_sets_cancelled(db_session: AsyncSession) -> None:
    user = await _create_user(db_session, email="owner4@example.com")
    service = AlertService(db_session)

    alert = await service.create_alert(
        user_id=user.id,
        payload=AlertCreate(
            asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("1")
        ),
    )
    cancelled = await service.cancel_alert(alert_id=alert.id, user_id=user.id)

    assert cancelled.status == AlertStatus.CANCELLED
    assert cancelled.deleted_at is not None
    with pytest.raises(NotFoundException):
        await service.get_owned_alert(alert_id=alert.id, user_id=user.id)


def test_evaluate_condition_above() -> None:
    from app.models.alert import Alert

    alert = Alert(
        asset_symbol="BTC", condition=AlertCondition.ABOVE, target_value=Decimal("100")
    )
    assert AlertService.evaluate_condition(alert, Decimal("150")) is True
    assert AlertService.evaluate_condition(alert, Decimal("50")) is False


def test_evaluate_condition_below() -> None:
    from app.models.alert import Alert

    alert = Alert(
        asset_symbol="BTC", condition=AlertCondition.BELOW, target_value=Decimal("100")
    )
    assert AlertService.evaluate_condition(alert, Decimal("50")) is True
    assert AlertService.evaluate_condition(alert, Decimal("150")) is False