"""Tests for the stdlib JWT token service, PBKDF2 hasher, and local auth provider."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from nexus.infrastructure.adapters.security.jwt_token_service import (
    InvalidToken,
    JwtTokenService,
)
from nexus.infrastructure.adapters.security.local_jwt_auth_provider import (
    AuthenticationError,
    LocalJwtAuthProvider,
)
from nexus.infrastructure.adapters.security.pbkdf2_hasher import Pbkdf2PasswordHasher
from nexus.infrastructure.adapters.system_clock import FixedClock


def test_issue_then_verify_roundtrip() -> None:
    clock = FixedClock(datetime(2026, 7, 3, tzinfo=UTC))
    svc = JwtTokenService("secret", clock)
    uid = uuid4()
    issued = svc.issue(uid, "a@b.co")
    principal = svc.verify(issued.token)
    assert principal.user_id == uid
    assert principal.email == "a@b.co"


def test_tampered_token_rejected() -> None:
    clock = FixedClock(datetime(2026, 7, 3, tzinfo=UTC))
    svc = JwtTokenService("secret", clock)
    token = svc.issue(uuid4(), "a@b.co").token
    header, payload, _sig = token.split(".")
    forged = f"{header}.{payload}.AAAA"
    with pytest.raises(InvalidToken):
        svc.verify(forged)


def test_expired_token_rejected() -> None:
    svc = JwtTokenService(
        "secret", FixedClock(datetime(2026, 7, 3, tzinfo=UTC)), ttl=timedelta(minutes=5)
    )
    token = svc.issue(uuid4(), "a@b.co").token
    later = JwtTokenService("secret", FixedClock(datetime(2026, 7, 3, 1, tzinfo=UTC)))
    with pytest.raises(InvalidToken):
        later.verify(token)


def test_wrong_secret_rejected() -> None:
    clock = FixedClock(datetime(2026, 7, 3, tzinfo=UTC))
    token = JwtTokenService("secret-a", clock).issue(uuid4(), "a@b.co").token
    with pytest.raises(InvalidToken):
        JwtTokenService("secret-b", clock).verify(token)


def test_local_auth_provider_maps_invalid_token() -> None:
    clock = FixedClock(datetime(2026, 7, 3, tzinfo=UTC))
    provider = LocalJwtAuthProvider(JwtTokenService("secret", clock))
    with pytest.raises(AuthenticationError):
        provider.authenticate("garbage")


def test_password_hash_roundtrip() -> None:
    hasher = Pbkdf2PasswordHasher(iterations=1000)  # low rounds keep the test fast
    hashed = hasher.hash("hunter2")
    assert hashed != "hunter2"
    assert hasher.verify("hunter2", hashed)
    assert not hasher.verify("wrong", hashed)


def test_password_verify_rejects_garbage_hash() -> None:
    assert not Pbkdf2PasswordHasher().verify("x", "not-a-valid-hash")
