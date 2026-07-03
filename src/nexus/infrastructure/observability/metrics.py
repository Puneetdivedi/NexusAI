"""Prometheus metrics.

Metrics live on a dedicated registry so imports are idempotent and tests can render a
clean snapshot.
"""

from __future__ import annotations

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
)

REGISTRY = CollectorRegistry()

workflow_runs_total = Counter(
    "nexus_workflow_runs_total",
    "Total workflow runs by terminal status.",
    labelnames=("status",),
    registry=REGISTRY,
)

http_request_duration_seconds = Histogram(
    "nexus_http_request_duration_seconds",
    "HTTP request duration in seconds.",
    labelnames=("method", "path"),
    registry=REGISTRY,
)


def render_metrics() -> tuple[bytes, str]:
    """Return the exposition payload and its content type."""
    return generate_latest(REGISTRY), CONTENT_TYPE_LATEST
