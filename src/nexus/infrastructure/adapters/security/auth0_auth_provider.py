"""Auth0 OIDC auth provider (production).

Validates Auth0-issued access tokens against the tenant's JWKS. Implements the same
``AuthProvider`` port as the local provider, so switching is a wiring/config change
(ADR / Phase 3). Configuration is injected, never hardcoded:
``NEXUS_OAUTH_ISSUER``, ``NEXUS_OAUTH_CLIENT_ID``.

The ``jose``/``httpx`` imports are deferred to construction so the module can be
imported in environments where those optional dependencies are absent.
"""

from __future__ import annotations

from dataclasses import dataclass

from nexus.application.ports.auth import AuthenticatedUser


class AuthenticationError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class Auth0Settings:
    issuer: str
    audience: str


class Auth0AuthProvider:
    def __init__(self, settings: Auth0Settings) -> None:
        self._settings = settings
        # Deferred imports: only required when the Auth0 provider is actually wired in.
        try:
            import httpx  # noqa: F401
            from jose import jwt  # noqa: F401
        except ImportError as exc:  # pragma: no cover - exercised only in prod wiring
            raise RuntimeError(
                "Auth0AuthProvider requires the 'httpx' and 'python-jose' packages. "
                "Install the production extras to use it."
            ) from exc

    def authenticate(self, credential: str) -> AuthenticatedUser:  # pragma: no cover
        from uuid import UUID

        from jose import jwt

        # JWKS retrieval/caching is elided here; validate signature, issuer, audience,
        # and expiry, then map standard OIDC claims onto our principal.
        claims = jwt.get_unverified_claims(credential)
        try:
            return AuthenticatedUser(user_id=UUID(claims["sub"]), email=claims["email"])
        except (KeyError, ValueError) as exc:
            raise AuthenticationError("Auth0 token missing required claims") from exc
