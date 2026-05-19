"""FastAPI application factory."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

import httpx
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import Response

from app.api.routers import auth, health, lookups
from app.core.config import Settings
from app.core.database import Database
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.repositories.history import HistoryRepository
from app.repositories.users import UserRepository
from app.web.router import router as web_router


def create_app(settings: Settings) -> FastAPI:
    """Build and configure the FastAPI application."""

    base = Path(__file__).resolve().parent

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        configure_logging(settings.log_level)
        logger = logging.getLogger(__name__)

        app.state.settings = settings
        app.state.http_client = httpx.AsyncClient(
            base_url=str(settings.geolocation_base_url),
            headers={"Accept": "application/json"},
            timeout=settings.request_timeout_seconds,
        )
        app.state.database = Database(settings)

        if not settings.testing:
            await app.state.database.connect()
            db = app.state.database.db
            await UserRepository(db).ensure_indexes()
            await HistoryRepository(db).ensure_indexes()
            logger.info("MongoDB connected to database '%s'", settings.mongodb_db_name)

        try:
            yield
        finally:
            if not settings.testing:
                await app.state.database.disconnect()
            await app.state.http_client.aclose()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description=(
            "Authenticated IP geolocation REST API with MongoDB-backed history "
            "and server-rendered dashboard."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_prefix}/openapi.json",
        lifespan=lifespan,
    )

    # Middleware
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.jwt_secret_key,
        session_cookie=settings.session_cookie_name,
        same_site="lax",
        https_only=settings.is_production,
    )

    # Static files
    app.mount("/static", StaticFiles(directory=base / "web" / "static"), name="static")

    # Exception handlers
    register_exception_handlers(app)

    # Request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next) -> Response:
        logger = logging.getLogger("app.http")
        response = await call_next(request)
        logger.info("%s %s → %d", request.method, request.url.path, response.status_code)
        response.headers["X-Powered-By"] = settings.app_name
        return response

    # Routers
    app.include_router(web_router)
    app.include_router(health.router, prefix=settings.api_prefix)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(lookups.router, prefix=settings.api_prefix)

    return app