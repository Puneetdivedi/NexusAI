"""Celery worker entrypoint.

Run with: ``celery -A apps.worker.main:celery_app worker`` (requires the ``prod`` extra).
The Celery app is built lazily so importing this module does not require Celery.
"""

from __future__ import annotations

from typing import Any


def build_celery_app() -> Any:  # pragma: no cover - requires the celery dependency
    from nexus.infrastructure.adapters.tasks.celery_app import create_celery
    from nexus.infrastructure.config import get_settings

    settings = get_settings()
    return create_celery(settings.redis_url)


def __getattr__(name: str) -> Any:  # pragma: no cover
    # Lazily expose ``celery_app`` for the Celery CLI without importing celery at import.
    if name == "celery_app":
        return build_celery_app()
    raise AttributeError(name)
