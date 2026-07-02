"""Data access for the ``alerts`` table."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.enums import AlertCondition, AlertStatus
from app.schemas.alert import AlertFilterParams

_SORTABLE_COLUMNS = {
    "created_at": Alert.created_at,
    "updated_at": Alert.updated_at,
    "target_value": Alert.target_value,
    "asset_symbol": Alert.asset_symbol,
}


class AlertRepository:
    """All SQLAlchemy query construction for ``Alert`` lives here, and only here."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _base_query(self, *, include_deleted: bool = False) -> Select:
        query = select(Alert)
        if not include_deleted:
            query = query.where(Alert.deleted_at.is_(None))
        return query

    async def get_by_id(self, alert_id: uuid.UUID) -> Alert | None:
        result = await self._session.execute(self._base_query().where(Alert.id == alert_id))
        return result.scalar_one_or_none()

    async def get_owned_by_id(self, alert_id: uuid.UUID, user_id: uuid.UUID) -> Alert | None:
        result = await self._session.execute(
            self._base_query().where(Alert.id == alert_id, Alert.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def count_active_for_user(self, user_id: uuid.UUID) -> int:
        result = await self._session.execute(
            select(func.count())
            .select_from(Alert)
            .where(
                Alert.user_id == user_id,
                Alert.status == AlertStatus.ACTIVE,
                Alert.deleted_at.is_(None),
            )
        )
        return result.scalar_one()

    async def count_total_and_active(self) -> tuple[int, int]:
        total_result = await self._session.execute(
            select(func.count()).select_from(Alert).where(Alert.deleted_at.is_(None))
        )
        active_result = await self._session.execute(
            select(func.count())
            .select_from(Alert)
            .where(Alert.status == AlertStatus.ACTIVE, Alert.deleted_at.is_(None))
        )
        return total_result.scalar_one(), active_result.scalar_one()

    async def create(
        self,
        *,
        user_id: uuid.UUID,
        asset_symbol: str,
        condition: AlertCondition,
        target_value: Decimal,
    ) -> Alert:
        alert = Alert(
            user_id=user_id,
            asset_symbol=asset_symbol,
            condition=condition,
            target_value=target_value,
            status=AlertStatus.ACTIVE,
        )
        self._session.add(alert)
        await self._session.flush()
        await self._session.refresh(alert)
        return alert

    async def update(self, alert: Alert, **fields: object) -> Alert:
        for key, value in fields.items():
            setattr(alert, key, value)
        await self._session.flush()
        await self._session.refresh(alert)
        return alert

    async def soft_delete(self, alert: Alert) -> Alert:
        alert.deleted_at = datetime.now(timezone.utc)
        alert.status = AlertStatus.CANCELLED
        await self._session.flush()
        await self._session.refresh(alert)
        return alert

    async def list_for_user(
        self, *, user_id: uuid.UUID, filters: AlertFilterParams, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        query = self._base_query().where(Alert.user_id == user_id)
        query = self._apply_filters(query, filters)
        return await self._paginate(query, filters, offset, limit)

    async def list_all(
        self, *, filters: AlertFilterParams, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        query = self._apply_filters(self._base_query(), filters)
        return await self._paginate(query, filters, offset, limit)

    async def list_active_by_symbol(self, asset_symbol: str) -> list[Alert]:
        result = await self._session.execute(
            self._base_query().where(
                Alert.status == AlertStatus.ACTIVE, Alert.asset_symbol == asset_symbol
            )
        )
        return list(result.scalars().all())

    async def list_distinct_active_symbols(self) -> list[str]:
        result = await self._session.execute(
            select(Alert.asset_symbol)
            .where(Alert.status == AlertStatus.ACTIVE, Alert.deleted_at.is_(None))
            .distinct()
        )
        return [row[0] for row in result.all()]

    async def _paginate(
        self, query: Select, filters: AlertFilterParams, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        count_query = select(func.count()).select_from(query.order_by(None).subquery())
        total = (await self._session.execute(count_query)).scalar_one()

        query = self._apply_sort(query, filters.sort).offset(offset).limit(limit)
        result = await self._session.execute(query)
        return list(result.scalars().all()), total

    @staticmethod
    def _apply_filters(query: Select, filters: AlertFilterParams) -> Select:
        if filters.status is not None:
            query = query.where(Alert.status == filters.status)
        if filters.asset_symbol is not None:
            query = query.where(Alert.asset_symbol == filters.asset_symbol)
        return query

    @staticmethod
    def _apply_sort(query: Select, sort: str) -> Select:
        descending = sort.startswith("-")
        field_name = sort.lstrip("-")
        column = _SORTABLE_COLUMNS[field_name]
        return query.order_by(column.desc() if descending else column.asc())