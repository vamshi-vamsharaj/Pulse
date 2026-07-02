"""Data access for the ``trigger_events`` table."""

from __future__ import annotations

import uuid
from datetime import date, datetime, time, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trigger_event import TriggerEvent


class TriggerEventRepository:
    """All SQLAlchemy query construction for ``TriggerEvent`` lives here, and only here."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, *, alert_id: uuid.UUID, price_at_trigger: Decimal) -> TriggerEvent:
        event = TriggerEvent(alert_id=alert_id, price_at_trigger=price_at_trigger)
        self._session.add(event)
        await self._session.flush()
        await self._session.refresh(event)
        return event

    async def list_for_alert(self, alert_id: uuid.UUID) -> list[TriggerEvent]:
        result = await self._session.execute(
            select(TriggerEvent)
            .where(TriggerEvent.alert_id == alert_id)
            .order_by(TriggerEvent.triggered_at.desc())
        )
        return list(result.scalars().all())

    async def count_triggered_today(self) -> int:
        today_start = datetime.combine(date.today(), time.min, tzinfo=timezone.utc)
        result = await self._session.execute(
            select(func.count())
            .select_from(TriggerEvent)
            .where(TriggerEvent.triggered_at >= today_start)
        )
        return result.scalar_one()