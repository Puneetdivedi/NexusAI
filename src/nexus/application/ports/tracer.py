"""Tracing port: a minimal span abstraction the application can use."""

from __future__ import annotations

from contextlib import AbstractContextManager
from typing import Protocol


class Span(Protocol):
    def set_attribute(self, key: str, value: str) -> None: ...


class Tracer(Protocol):
    def span(self, name: str) -> AbstractContextManager[Span]:
        """Open a span; closing the context ends it."""
        ...
