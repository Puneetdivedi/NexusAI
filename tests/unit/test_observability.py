"""Tests for tracing, metrics, request context, and logging setup."""

from __future__ import annotations

from nexus.infrastructure.adapters.observability.noop_tracer import NoOpTracer
from nexus.infrastructure.logging import configure_logging
from nexus.infrastructure.observability.context import get_request_id, set_request_id
from nexus.infrastructure.observability.metrics import render_metrics, workflow_runs_total


def test_noop_tracer_span_is_usable() -> None:
    tracer = NoOpTracer()
    with tracer.span("unit") as span:
        span.set_attribute("k", "v")  # must not raise


def test_request_id_context_roundtrip() -> None:
    set_request_id("abc-123")
    assert get_request_id() == "abc-123"


def test_metrics_counter_renders() -> None:
    workflow_runs_total.labels(status="succeeded").inc()
    payload, content_type = render_metrics()
    assert b"nexus_workflow_runs_total" in payload
    assert "text/plain" in content_type


def test_configure_logging_is_idempotent() -> None:
    configure_logging(json_logs=True)
    configure_logging(json_logs=False)  # reconfiguring must not raise
