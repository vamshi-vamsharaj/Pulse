"""Data access for the ``users`` table."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User


class UserRepository:
    """All SQLAlchemy query construction for ``User`` lives here, and only here."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self._session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, *, email: str, plain_password: str) -> User:
        user = User(email=email, hashed_password=hash_password(plain_password))
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def deactivate(self, user: User) -> User:
        user.is_active = False
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def list_paginated(self, *, offset: int, limit: int) -> tuple[list[User], int]:
        count_result = await self._session.execute(select(func.count()).select_from(User))
        total = count_result.scalar_one()

        result = await self._session.execute(
            select(User).order_by(User.created_at.desc()).offset(offset).limit(limit)
        )
        return list(result.scalars().all()), total

    async def count_all(self) -> int:
        result = await self._session.execute(select(func.count()).select_from(User))
        return result.scalar_one()

    async def count_active(self) -> int:
        result = await self._session.execute(
            select(func.count()).select_from(User).where(User.is_active.is_(True))
        )
        return result.scalar_one()