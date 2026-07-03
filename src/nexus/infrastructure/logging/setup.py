"""structlog-based logging setup that injects the request id into every event."""

from __future__ import annotations

import structlog
from structlog.types import EventDict, WrappedLogger

from nexus.infrastructure.observability.context import get_request_id


def _add_request_id(_logger: WrappedLogger, _method: str, event: EventDict) -> EventDict:
    request_id = get_request_id()
    if request_id:
        event["request_id"] = request_id
    return event


def configure_logging(*, json_logs: bool = True) -> None:
    renderer: structlog.types.Processor = (
        structlog.processors.JSONRenderer() if json_logs else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _add_request_id,
            renderer,
        ],
        cache_logger_on_first_use=True,
    )
