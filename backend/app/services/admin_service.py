"""Business logic for admin-only operations."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.alert import Alert
from app.models.user import User
from app.repositories.alert_repository import AlertRepository
from app.repositories.trigger_event_repository import TriggerEventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.admin import AdminStatsResponse
from app.schemas.alert import AlertFilterParams


class AdminService:
    """User management and system-wide reporting, restricted to admins by RBAC."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)
        self._alerts = AlertRepository(session)
        self._trigger_events = TriggerEventRepository(session)

    async def list_users(self, *, offset: int, limit: int) -> tuple[list[User], int]:
        return await self._users.list_paginated(offset=offset, limit=limit)

    async def deactivate_user(self, *, user_id: uuid.UUID) -> User:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundException("User not found.")
        return await self._users.deactivate(user)

    async def list_all_alerts(
        self, *, filters: AlertFilterParams, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        return await self._alerts.list_all(filters=filters, offset=offset, limit=limit)

    async def get_stats(self) -> AdminStatsResponse:
        total_users = await self._users.count_all()
        active_users = await self._users.count_active()
        total_alerts, active_alerts = await self._alerts.count_total_and_active()
        triggers_today = await self._trigger_events.count_triggered_today()

        return AdminStatsResponse(
            total_users=total_users,
            active_users=active_users,
            total_alerts=total_alerts,
            active_alerts=active_alerts,
            triggers_today=triggers_today,
        )