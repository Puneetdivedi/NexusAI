"""Local JWT auth provider (development).

Verifies bearer tokens issued by our own ``JwtTokenService``. Bound to the
``AuthProvider`` port in development; production binds Auth0 instead.
"""

from __future__ import annotations

from nexus.application.ports.auth import AuthenticatedUser
from nexus.infrastructure.adapters.security.jwt_token_service import (
    InvalidToken,
    JwtTokenService,
)


class AuthenticationError(Exception):
    """Raised when a credential cannot be authenticated."""


class LocalJwtAuthProvider:
    def __init__(self, tokens: JwtTokenService) -> None:
        self._tokens = tokens

    def authenticate(self, credential: str) -> AuthenticatedUser:
        try:
            return self._tokens.verify(credential)
        except InvalidToken as exc:
            raise AuthenticationError(str(exc)) from exc
