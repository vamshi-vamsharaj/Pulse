"""FastAPI application entry point."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config import get_settings
from app.core.logger import configure_logging, logger
from app.db.session import engine
from app.middleware.error_handler import register_exception_handlers
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.workers.alert_evaluator import create_scheduler

_settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Run startup/shutdown hooks around the application's request-serving lifetime."""
    configure_logging()
    logger.info(f"Starting {_settings.APP_NAME} in '{_settings.APP_ENV}' mode.")

    scheduler = create_scheduler()
    scheduler.start()
    logger.info(
        f"Alert evaluator scheduled every {_settings.ALERT_EVALUATION_INTERVAL_SECONDS}s."
    )

    yield

    scheduler.shutdown(wait=False)
    logger.info(f"Shutting down {_settings.APP_NAME}.")
    await engine.dispose()


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    application = FastAPI(
        title=_settings.APP_NAME,
        version="0.1.0",
        debug=_settings.DEBUG,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # Added last so it is the outermost layer, binding a request ID before
    # any other middleware (including CORS) runs.
    application.add_middleware(RequestIDMiddleware)
    application.add_middleware(SecurityHeadersMiddleware)

    register_exception_handlers(application)

    application.include_router(api_router, prefix=_settings.API_V1_PREFIX)

    return application


app = create_app()