"""Celery application factory (production).

The ``celery`` import is deferred so this module loads without the optional dependency.
"""

from __future__ import annotations

from typing import Any


def create_celery(broker_url: str, backend_url: str | None = None) -> Any:  # pragma: no cover
    from celery import Celery

    app = Celery("nexus", broker=broker_url, backend=backend_url or broker_url)
    app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        task_track_started=True,
    )
    return app
