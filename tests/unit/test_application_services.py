"""Tests for the application use cases against in-memory adapters."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import pytest

from nexus.application.errors import (
    AuthenticationFailedError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from nexus.application.identity.dtos import (
    CreateOrganizationCommand,
    LoginCommand,
    RegisterUserCommand,
)
from nexus.application.identity.services import IdentityService
from nexus.application.workflows.dtos import StartWorkflowCommand
from nexus.application.workflows.services import WorkflowService
from nexus.domain.identity.roles import Role
from nexus.infrastructure.adapters.persistence.in_memory import InMemoryUnitOfWork
from nexus.infrastructure.adapters.security.jwt_token_service import JwtTokenService
from nexus.infrastructure.adapters.security.pbkdf2_hasher import Pbkdf2PasswordHasher
from nexus.infrastructure.adapters.system_clock import FixedClock


def _identity_service(uow: InMemoryUnitOfWork) -> IdentityService:
    clock = FixedClock(datetime(2026, 7, 3, tzinfo=UTC))
    return IdentityService(
        uow, Pbkdf2PasswordHasher(iterations=1000), JwtTokenService("secret", clock)
    )


async def test_register_then_login_issues_token() -> None:
    uow = InMemoryUnitOfWork()
    svc = _identity_service(uow)
    await svc.register_user(RegisterUserCommand(email="a@b.co", display_name="A", password="pw"))
    token = await svc.login(LoginCommand(email="A@b.co", password="pw"))
    assert token.access_token
    assert token.token_type == "bearer"


async def test_duplicate_registration_conflicts() -> None:
    svc = _identity_service(InMemoryUnitOfWork())
    cmd = RegisterUserCommand(email="a@b.co", display_name="A", password="pw")
    await svc.register_user(cmd)
    with pytest.raises(ConflictError):
        await svc.register_user(cmd)


async def test_login_wrong_password_rejected() -> None:
    svc = _identity_service(InMemoryUnitOfWork())
    await svc.register_user(RegisterUserCommand(email="a@b.co", display_name="A", password="pw"))
    with pytest.raises(AuthenticationFailedError):
        await svc.login(LoginCommand(email="a@b.co", password="nope"))


async def test_create_org_requires_existing_owner() -> None:
    svc = _identity_service(InMemoryUnitOfWork())
    with pytest.raises(NotFoundError):
        await svc.create_organization(
            CreateOrganizationCommand(name="Acme", slug="acme", owner_id=uuid4())
        )


async def test_owner_can_add_member_but_viewer_cannot() -> None:
    uow = InMemoryUnitOfWork()
    svc = _identity_service(uow)
    owner = await svc.register_user(
        RegisterUserCommand(email="owner@b.co", display_name="O", password="pw")
    )
    newbie = await svc.register_user(
        RegisterUserCommand(email="n@b.co", display_name="N", password="pw")
    )
    org = await svc.create_organization(
        CreateOrganizationCommand(name="Acme", slug="acme", owner_id=owner.id)
    )
    updated = await svc.add_member(owner.id, org.id, newbie.id, Role.MEMBER)
    assert updated.member_count == 2

    # A non-owner (the freshly added member) lacks ORG_MANAGE.
    with pytest.raises(PermissionDeniedError):
        await svc.add_member(newbie.id, org.id, owner.id, Role.VIEWER)


class _EchoOrchestrator:
    async def run(self, graph_name: str, inputs: dict[str, Any]) -> dict[str, Any]:
        return {"echo": inputs, "graph": graph_name}


class _FailingOrchestrator:
    async def run(self, graph_name: str, inputs: dict[str, Any]) -> dict[str, Any]:
        raise RuntimeError("kaboom")


async def test_workflow_start_succeeds_and_persists() -> None:
    uow = InMemoryUnitOfWork()
    svc = WorkflowService(uow, _EchoOrchestrator())
    view = await svc.start(StartWorkflowCommand(project_id=uuid4(), graph_name="research"))
    assert view.status == "succeeded"
    assert view.outputs["graph"] == "research"
    fetched = await svc.get(view.id)
    assert fetched.status == "succeeded"


async def test_workflow_failure_is_recorded() -> None:
    uow = InMemoryUnitOfWork()
    svc = WorkflowService(uow, _FailingOrchestrator())
    view = await svc.start(StartWorkflowCommand(project_id=uuid4(), graph_name="research"))
    assert view.status == "failed"
    assert view.error == "kaboom"
