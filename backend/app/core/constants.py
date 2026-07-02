"""Shared constants and enumerations used across the application."""

from __future__ import annotations

from enum import Enum


class ErrorCode(str, Enum):
    """Machine-readable error codes returned in the error envelope."""

    VALIDATION_ERROR = "VALIDATION_ERROR"
    AUTHENTICATION_ERROR = "AUTHENTICATION_ERROR"
    AUTHORIZATION_ERROR = "AUTHORIZATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    CONFLICT = "CONFLICT"
    RATE_LIMITED = "RATE_LIMITED"
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"


class TokenType(str, Enum):
    """JWT token category, embedded in the ``type`` claim."""

    ACCESS = "access"


REQUEST_ID_HEADER = "X-Request-ID"
JWT_SUBJECT_CLAIM = "sub"
JWT_TYPE_CLAIM = "type"
JWT_ID_CLAIM = "jti"