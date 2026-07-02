"""Structured logging configuration.

Loguru is the single logging backend for the application. Standard-library
loggers used internally by Uvicorn and SQLAlchemy are intercepted and routed
through Loguru so every log line — regardless of origin — shares the same
format and carries the current request's ID.
"""

from __future__ import annotations

import logging
import sys
from contextvars import ContextVar
from types import FrameType

from loguru import logger

from app.config import get_settings

# Holds the current request's ID for the lifetime of that request/task.
# Set by RequestIDMiddleware, read by the Loguru patcher below.
request_id_ctx_var: ContextVar[str] = ContextVar("request_id", default="-")

_settings = get_settings()

_CONSOLE_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>req_id={extra[request_id]}</cyan> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
    "<level>{message}</level>"
)


def _patch_record(record: dict) -> None:
    """Inject the active request ID into every log record's extra data."""
    record["extra"]["request_id"] = request_id_ctx_var.get()


class InterceptHandler(logging.Handler):
    """Redirects stdlib ``logging`` records into Loguru.

    Uvicorn and SQLAlchemy log through the standard library. Without this
    handler, their output would bypass Loguru entirely and appear in a
    different format with no request-ID correlation.
    """

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame: FrameType | None = logging.currentframe()
        depth = 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def configure_logging() -> None:
    """Configure Loguru sinks and redirect stdlib logging through them.

    Must be called once, during application startup, before any log line
    is expected to carry the standard format.
    """
    logger.remove()
    logger.configure(patcher=_patch_record, extra={"request_id": "-"})

    if _settings.is_production:
        logger.add(
            sys.stdout,
            level=_settings.LOG_LEVEL,
            serialize=True,
            backtrace=False,
            diagnose=False,
        )
    else:
        logger.add(
            sys.stdout,
            level=_settings.LOG_LEVEL,
            format=_CONSOLE_FORMAT,
            colorize=True,
            backtrace=True,
            diagnose=True,
        )

    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access", "sqlalchemy.engine"):
        std_logger = logging.getLogger(logger_name)
        std_logger.handlers = [InterceptHandler()]
        std_logger.propagate = False


__all__ = ["configure_logging", "logger", "request_id_ctx_var"]