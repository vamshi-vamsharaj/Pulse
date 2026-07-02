"""Business logic for registration, login, and token issuance."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import AuthenticationException, ConflictException
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository

_settings = get_settings()


class AuthService:
    """Registration, authentication, and access-token issuance."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)

    async def register(self, *, email: str, password: str) -> User:
        existing = await self._users.get_by_email(email)
        if existing is not None:
            raise ConflictException("An account with this email already exists.")
        return await self._users.create(email=email, plain_password=password)

    async def authenticate(self, *, email: str, password: str) -> User:
        # Look up first, then verify — but always raise the same generic
        # message on either failure so a caller cannot enumerate registered
        # emails by comparing error responses.
        user = await self._users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationException("Invalid email or password.")
        if not user.is_active:
            raise AuthenticationException("This account has been deactivated.")
        return user

    @staticmethod
    def issue_access_token(user: User) -> str:
        return create_access_token(subject=str(user.id), extra_claims={"role": user.role.value})

    @property
    def access_token_ttl_seconds(self) -> int:
        return _settings.JWT_EXPIRE_MINUTES * 60