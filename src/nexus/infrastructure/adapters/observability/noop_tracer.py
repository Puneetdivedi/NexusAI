"""No-op tracer: the default when OpenTelemetry is not configured."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager


class _NoOpSpan:
    def set_attribute(self, key: str, value: str) -> None:
        return None


class NoOpTracer:
    @contextmanager
    def span(self, name: str) -> Iterator[_NoOpSpan]:
        yield _NoOpSpan()
