"""Maps domain and application errors to HTTP responses.

Keeps transport concerns out of the application layer: use cases raise semantic
errors; this module decides the status codes.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from nexus.application.errors import (
    ApplicationError,
    AuthenticationFailedError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from nexus.domain.shared.errors import DomainError

_STATUS_BY_ERROR: list[tuple[type[Exception], int]] = [
    (NotFoundError, 404),
    (PermissionDeniedError, 403),
    (AuthenticationFailedError, 401),
    (ConflictError, 409),
    (DomainError, 400),
    (ApplicationError, 400),
]


def _status_for(exc: Exception) -> int:
    for error_type, status in _STATUS_BY_ERROR:
        if isinstance(exc, error_type):
            return status
    return 500


def register_error_handlers(app: FastAPI) -> None:
    async def handle(request: Request, exc: Exception) -> JSONResponse:
        status = _status_for(exc)
        return JSONResponse(
            status_code=status,
            content={"error": {"type": type(exc).__name__, "detail": str(exc)}},
        )

    for error_type, _ in _STATUS_BY_ERROR:
        app.add_exception_handler(error_type, handle)
