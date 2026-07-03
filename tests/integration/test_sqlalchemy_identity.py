"""Integration tests for the SQLAlchemy repositories and Unit of Work."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from nexus.domain.identity.organization import Organization
from nexus.domain.identity.roles import Role
from nexus.domain.identity.user import User
from nexus.domain.identity.value_objects import Email, Slug
from nexus.domain.workflows.run import WorkflowRun
from nexus.domain.workflows.status import WorkflowStatus
from nexus.infrastructure.adapters.persistence.sqlalchemy.unit_of_work import (
    SqlAlchemyUnitOfWork,
)

Factory = async_sessionmaker[AsyncSession]


async def test_user_roundtrip(session_factory: Factory) -> None:
    user = User.register(Email("Alice@Example.com"), "Alice")
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        await uow.users.add(user)
        await uow.commit()

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        fetched = await uow.users.get(user.id)
        by_email = await uow.users.get_by_email("alice@example.com")

    assert fetched is not None
    assert fetched.email.value == "alice@example.com"
    assert by_email is not None
    assert by_email.id == user.id


async def test_rollback_discards_changes(session_factory: Factory) -> None:
    user = User.register(Email("bob@example.com"), "Bob")
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        await uow.users.add(user)
        await uow.rollback()

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        assert await uow.users.get(user.id) is None


async def test_organization_with_members_roundtrip(session_factory: Factory) -> None:
    owner = User.register(Email("owner@example.com"), "Owner")
    org = Organization.create("Acme", Slug("acme"), owner_id=owner.id)
    member = User.register(Email("m@example.com"), "Member")
    org.add_member(member.id, Role.MEMBER)

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        await uow.organizations.add(org)
        await uow.commit()

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        fetched = await uow.organizations.get(org.id)

    assert fetched is not None
    assert fetched.slug.value == "acme"
    assert fetched.member(owner.id).role is Role.OWNER
    assert fetched.member(member.id).role is Role.MEMBER


async def test_workflow_run_persist_and_update(session_factory: Factory) -> None:
    from uuid import uuid4

    run = WorkflowRun.create(project_id=uuid4(), graph_name="research")
    run.start()
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        await uow.workflow_runs.add(run)
        await uow.commit()

    run.succeed()
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        await uow.workflow_runs.update(run)
        await uow.commit()

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        fetched = await uow.workflow_runs.get(run.id)

    assert fetched is not None
    assert fetched.status is WorkflowStatus.SUCCEEDED
