"""FastAPI dependency providers.

This is where auth is *enforced* (deciding a request must carry a valid
token, or that a role must match) as opposed to ``core/security.py``, where
it is *implemented* (hashing, encoding, decoding).
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationException, AuthorizationException
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository

_bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Resolve the authenticated ``User`` from the request's bearer token."""
    if credentials is None:
        raise AuthenticationException("Not authenticated.")

    payload = decode_access_token(credentials.credentials)
    user_id_raw = payload.get("sub")
    if not user_id_raw:
        raise AuthenticationException("Token payload is missing a subject.")

    try:
        user_id = uuid.UUID(user_id_raw)
    except ValueError as exc:
        raise AuthenticationException("Token subject is not a valid user ID.") from exc

    user = await UserRepository(db).get_by_id(user_id)
    if user is None or not user.is_active:
        raise AuthenticationException("User no longer exists or is inactive.")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*allowed_roles: UserRole):
    """Build a dependency that only admits users whose role is in ``allowed_roles``."""

    async def _dependency(current_user: CurrentUser) -> User:
        if current_user.role not in allowed_roles:
            raise AuthorizationException("You do not have permission to perform this action.")
        return current_user

    return _dependency


RequireAdmin = Annotated[User, Depends(require_role(UserRole.ADMIN))]