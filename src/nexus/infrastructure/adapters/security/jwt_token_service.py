"""JWT token service (HS256) implemented with the standard library.

Issues and verifies compact JWTs without a third-party JWT dependency, keeping the
development auth path self-contained. Implements the ``TokenService`` port.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from collections.abc import Mapping
from datetime import timedelta
from uuid import UUID

from nexus.application.ports.auth import AccessToken, AuthenticatedUser
from nexus.application.ports.clock import Clock


class InvalidToken(Exception):
    """Raised when a token is malformed, tampered with, or expired."""


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


class JwtTokenService:
    def __init__(self, secret: str, clock: Clock, *, ttl: timedelta = timedelta(hours=1)) -> None:
        if not secret:
            raise ValueError("JWT secret must not be empty")
        self._secret = secret.encode("utf-8")
        self._clock = clock
        self._ttl = ttl

    def issue(self, subject: UUID, email: str) -> AccessToken:
        now = self._clock.now()
        expires_at = now + self._ttl
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": str(subject),
            "email": email,
            "iat": int(now.timestamp()),
            "exp": int(expires_at.timestamp()),
        }
        signing_input = f"{self._encode(header)}.{self._encode(payload)}"
        token = f"{signing_input}.{self._sign(signing_input)}"
        return AccessToken(token=token, expires_at=expires_at)

    def verify(self, token: str) -> AuthenticatedUser:
        try:
            header_seg, payload_seg, signature = token.split(".")
        except ValueError as exc:
            raise InvalidToken("Malformed token") from exc

        signing_input = f"{header_seg}.{payload_seg}"
        if not hmac.compare_digest(self._sign(signing_input), signature):
            raise InvalidToken("Bad signature")

        payload = json.loads(_b64url_decode(payload_seg))
        if int(payload["exp"]) < int(self._clock.now().timestamp()):
            raise InvalidToken("Token expired")
        return AuthenticatedUser(user_id=UUID(payload["sub"]), email=payload["email"])

    def _encode(self, obj: Mapping[str, object]) -> str:
        return _b64url_encode(json.dumps(obj, separators=(",", ":")).encode("utf-8"))

    def _sign(self, signing_input: str) -> str:
        digest = hmac.new(self._secret, signing_input.encode("ascii"), hashlib.sha256).digest()
        return _b64url_encode(digest)
