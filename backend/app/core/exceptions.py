"""Domain-level exceptions.

Services and repositories raise these instead of FastAPI's ``HTTPException``,
keeping business logic framework-agnostic. The global exception handler
(``app/middleware/error_handler.py``) is the only place that translates them
into HTTP responses.
"""

from __future__ import annotations

from app.core.constants import ErrorCode


class AppException(Exception):
    """Base class for all application-raised, HTTP-mappable exceptions."""

    status_code: int = 500
    error_code: ErrorCode = ErrorCode.INTERNAL_SERVER_ERROR

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        self.message = message
        self.errors = errors or []
        super().__init__(message)


class ValidationException(AppException):
    """Raised when a request fails a business validation rule."""

    status_code = 400
    error_code = ErrorCode.VALIDATION_ERROR


class AuthenticationException(AppException):
    """Raised when credentials or a token are missing, invalid, or expired."""

    status_code = 401
    error_code = ErrorCode.AUTHENTICATION_ERROR


class AuthorizationException(AppException):
    """Raised when an authenticated principal lacks permission for an action."""

    status_code = 403
    error_code = ErrorCode.AUTHORIZATION_ERROR


class NotFoundException(AppException):
    """Raised when a requested resource does not exist or is not owned by the caller."""

    status_code = 404
    error_code = ErrorCode.NOT_FOUND


class ConflictException(AppException):
    """Raised when an operation conflicts with existing state (e.g. duplicate email)."""

    status_code = 409
    error_code = ErrorCode.CONFLICT


class RateLimitException(AppException):
    """Raised when a caller exceeds an enforced rate limit."""

    status_code = 429
    error_code = ErrorCode.RATE_LIMITED