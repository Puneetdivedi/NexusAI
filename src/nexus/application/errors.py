"""Application-layer errors, distinct from domain invariant violations.

These represent use-case failures (not found, forbidden, bad credentials). The
interface layer maps them to transport responses (e.g. HTTP 404/403/401).
"""

from __future__ import annotations


class ApplicationError(Exception):
    """Base class for use-case failures."""


class NotFoundError(ApplicationError):
    pass


class PermissionDeniedError(ApplicationError):
    pass


class AuthenticationFailedError(ApplicationError):
    pass


class ConflictError(ApplicationError):
    pass
