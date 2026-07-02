"""Business logic for the Alert domain."""

from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import NotFoundException, ValidationException
from app.core.logger import logger
from app.models.alert import Alert
from app.models.enums import AlertCondition, AlertStatus
from app.models.trigger_event import TriggerEvent
from app.repositories.alert_repository import AlertRepository
from app.repositories.trigger_event_repository import TriggerEventRepository
from app.schemas.alert import AlertCreate, AlertFilterParams, AlertUpdate

_settings = get_settings()


class AlertService:
    """Ownership validation, lifecycle rules, and evaluation for alerts."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._alerts = AlertRepository(session)
        self._trigger_events = TriggerEventRepository(session)

    async def create_alert(self, *, user_id: uuid.UUID, payload: AlertCreate) -> Alert:
        active_count = await self._alerts.count_active_for_user(user_id)
        if active_count >= _settings.ALERT_MAX_ACTIVE_PER_USER:
            raise ValidationException(
                f"You have reached the maximum of {_settings.ALERT_MAX_ACTIVE_PER_USER} "
                "active alerts."
            )
        return await self._alerts.create(
            user_id=user_id,
            asset_symbol=payload.asset_symbol,
            condition=payload.condition,
            target_value=payload.target_value,
        )

    async def get_owned_alert(self, *, alert_id: uuid.UUID, user_id: uuid.UUID) -> Alert:
        alert = await self._alerts.get_owned_by_id(alert_id, user_id)
        if alert is None:
            # Same 404 whether the alert doesn't exist or simply isn't
            # owned by this caller — never leak the existence of another
            # user's resource.
            raise NotFoundException("Alert not found.")
        return alert

    async def list_alerts_for_user(
        self, *, user_id: uuid.UUID, filters: AlertFilterParams, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        return await self._alerts.list_for_user(
            user_id=user_id, filters=filters, offset=offset, limit=limit
        )

    async def update_alert(
        self, *, alert_id: uuid.UUID, user_id: uuid.UUID, payload: AlertUpdate
    ) -> Alert:
        alert = await self.get_owned_alert(alert_id=alert_id, user_id=user_id)
        if alert.status != AlertStatus.ACTIVE:
            raise ValidationException("Only active alerts can be updated.")

        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            raise ValidationException("At least one field must be provided to update.")
        return await self._alerts.update(alert, **updates)

    async def cancel_alert(self, *, alert_id: uuid.UUID, user_id: uuid.UUID) -> Alert:
        alert = await self.get_owned_alert(alert_id=alert_id, user_id=user_id)
        if alert.status != AlertStatus.ACTIVE:
            raise ValidationException("Only active alerts can be cancelled.")
        return await self._alerts.soft_delete(alert)

    async def get_trigger_history(
        self, *, alert_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[TriggerEvent]:
        await self.get_owned_alert(alert_id=alert_id, user_id=user_id)
        return await self._trigger_events.list_for_alert(alert_id)

    @staticmethod
    def evaluate_condition(alert: Alert, current_price: Decimal) -> bool:
        """Return ``True`` if ``alert``'s condition is met at ``current_price``."""
        if alert.condition == AlertCondition.ABOVE:
            return current_price >= alert.target_value
        if alert.condition == AlertCondition.BELOW:
            return current_price <= alert.target_value
        return False

    async def mark_triggered(self, *, alert: Alert, price: Decimal) -> None:
        """Record a trigger event and flip the alert to ``TRIGGERED``."""
        await self._trigger_events.create(alert_id=alert.id, price_at_trigger=price)
        await self._alerts.update(alert, status=AlertStatus.TRIGGERED)
        logger.info(
            f"Alert {alert.id} triggered: {alert.asset_symbol} "
            f"{alert.condition.value} {alert.target_value} (price={price})."
        )