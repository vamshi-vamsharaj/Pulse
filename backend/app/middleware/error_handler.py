"""Global exception handling.

Every exception the API can raise — domain exceptions, request validation
errors, routing-level HTTP exceptions, and truly unexpected exceptions —
is normalized here into the single error envelope::

    {"success": false, "message": "...", "errors": ["..."]}

No route is ever allowed to leak an unformatted traceback to the client.
"""

from __future__ import annotations

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request

from app.core.exceptions import AppException
from app.core.logger import logger


def _error_response(
    status_code: int, message: str, errors: list[str] | None = None
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "message": message, "errors": errors or []},
    )


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle domain exceptions raised by services and repositories."""
    logger.warning(f"{exc.error_code.value} on {request.url.path}: {exc.message}")
    return _error_response(exc.status_code, exc.message, exc.errors)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic/FastAPI request validation failures."""
    errors = [
        f"{'.'.join(str(loc) for loc in err['loc'] if loc != 'body')}: {err['msg']}"
        for err in exc.errors()
    ]
    logger.warning(f"Validation error on {request.url.path}: {errors}")
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_ENTITY, "Request validation failed.", errors
    )


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Handle explicit Starlette/FastAPI HTTP exceptions (e.g. 404 on unknown routes)."""
    logger.warning(f"HTTP {exc.status_code} on {request.url.path}: {exc.detail}")
    return _error_response(exc.status_code, str(exc.detail))


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all safety net for any exception not otherwise handled above."""
    logger.exception(f"Unhandled exception on {request.url.path}: {exc}")
    return _error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "An unexpected error occurred. Please try again later.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Attach all global exception handlers to the FastAPI application."""
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)