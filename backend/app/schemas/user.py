"""Request/response schemas for authentication and user profiles."""

from __future__ import annotations

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import UserRole

_PASSWORD_MIN_LENGTH = 8
_PASSWORD_DIGIT_RE = re.compile(r"\d")


class UserCreate(BaseModel):
    """Payload for ``POST /auth/register``. Deliberately has no ``role`` field."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=_PASSWORD_MIN_LENGTH, max_length=128)

    @field_validator("password")
    @classmethod
    def password_must_contain_digit(cls, value: str) -> str:
        if not _PASSWORD_DIGIT_RE.search(value):
            raise ValueError("Password must contain at least one digit.")
        return value


class UserLogin(BaseModel):
    """Payload for ``POST /auth/login``."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    """Public-facing user representation. Never includes ``hashed_password``."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    """The token payload returned on successful login."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int