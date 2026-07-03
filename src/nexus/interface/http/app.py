"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from nexus import __version__
from nexus.infrastructure.logging import configure_logging
from nexus.interface.http.container import Container, build_container
from nexus.interface.http.errors import register_error_handlers
from nexus.interface.http.middleware import RequestIdMiddleware
from nexus.interface.http.routers import auth, health, metrics, workflows


def create_app(container: Container | None = None) -> FastAPI:
    configure_logging()
    app = FastAPI(title="NexusAI", version=__version__)
    app.state.container = container or build_container()

    app.add_middleware(RequestIdMiddleware)
    register_error_handlers(app)

    app.include_router(health.router)
    app.include_router(metrics.router)
    app.include_router(auth.router)
    app.include_router(workflows.router)
    return app
