"""Password hashing and JWT issuance/verification.

This module implements security primitives only. Enforcement — deciding
*when* a token must be valid, or *who* is allowed to call an endpoint — lives
in ``app/core/dependencies.py`` (added in the authentication batch), which
depends on the functions defined here.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from passlib.context import CryptContext

from app.config import get_settings
from app.core.constants import TokenType
from app.core.exceptions import AuthenticationException

_settings = get_settings()

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password with bcrypt (cost factor 12)."""
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return _pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str, extra_claims: dict[str, Any] | None = None) -> str:
    """Issue a signed JWT access token for the given subject (typically a user ID).

    Args:
        subject: The value placed in the ``sub`` claim — the user's UUID as a string.
        extra_claims: Additional claims to embed, e.g. ``{"role": "admin"}``.

    Returns:
        The encoded JWT as a compact string.
    """
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=_settings.JWT_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": expires_at,
        "jti": uuid.uuid4().hex,
        "type": TokenType.ACCESS.value,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, _settings.JWT_SECRET_KEY, algorithm=_settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access token.

    Raises:
        AuthenticationException: If the token is expired, malformed, has an
            invalid signature, or is not an access token.
    """
    try:
        payload = jwt.decode(
            token,
            _settings.JWT_SECRET_KEY,
            algorithms=[_settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationException("Access token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthenticationException("Could not validate access token.") from exc

    if payload.get("type") != TokenType.ACCESS.value:
        raise AuthenticationException("Invalid token type.")

    return payload