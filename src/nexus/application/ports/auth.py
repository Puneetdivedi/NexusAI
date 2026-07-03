"""Authentication ports.

The application depends only on these interfaces. In development we bind them to a
local JWT + password implementation; in production the ``AuthProvider`` is bound to
Auth0 (ADR / Phase 3) without changing any use case.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AccessToken:
    """An issued bearer token and its expiry."""

    token: str
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class AuthenticatedUser:
    """The verified principal extracted from a credential."""

    user_id: UUID
    email: str


class PasswordHasher(Protocol):
    def hash(self, plain: str) -> str: ...
    def verify(self, plain: str, hashed: str) -> bool: ...


class TokenService(Protocol):
    def issue(self, subject: UUID, email: str) -> AccessToken: ...
    def verify(self, token: str) -> AuthenticatedUser: ...


class AuthProvider(Protocol):
    """Verifies an inbound credential and returns the authenticated principal.

    Implementations: local JWT (dev) and Auth0 OIDC (prod).
    """

    def authenticate(self, credential: str) -> AuthenticatedUser: ...
