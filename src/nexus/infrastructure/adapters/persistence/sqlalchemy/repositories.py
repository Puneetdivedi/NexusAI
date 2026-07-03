"""SQLAlchemy implementations of the repository ports.

Each repository maps between ORM rows and domain aggregates so the domain never
depends on SQLAlchemy.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.domain.identity.organization import Membership, Organization
from nexus.domain.identity.roles import Role
from nexus.domain.identity.user import User
from nexus.domain.identity.value_objects import Email, Slug
from nexus.domain.workflows.run import WorkflowRun
from nexus.domain.workflows.status import WorkflowStatus
from nexus.infrastructure.adapters.persistence.sqlalchemy.models import (
    MembershipRow,
    OrganizationRow,
    UserRow,
    WorkflowRunRow,
)


class SqlAlchemyUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: User) -> None:
        self._session.add(
            UserRow(
                id=user.id,
                email=user.email.value,
                display_name=user.display_name,
                is_active=user.is_active,
                password_hash=user.password_hash,
            )
        )

    async def get(self, user_id: UUID) -> User | None:
        row = await self._session.get(UserRow, user_id)
        return self._to_domain(row) if row else None

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(UserRow).where(UserRow.email == email.strip().lower())
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._to_domain(row) if row else None

    @staticmethod
    def _to_domain(row: UserRow) -> User:
        return User(
            row.id,
            Email(row.email),
            row.display_name,
            is_active=row.is_active,
            password_hash=row.password_hash,
        )


class SqlAlchemyOrganizationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, org: Organization) -> None:
        # merge() upserts by primary key, so this doubles as insert and save. Membership
        # rows are reconciled by their composite key via the cascading relationship.
        row = OrganizationRow(id=org.id, name=org.name, slug=org.slug.value)
        row.memberships = [
            MembershipRow(organization_id=org.id, user_id=m.user_id, role=m.role.value)
            for m in org.members
        ]
        await self._session.merge(row)

    async def get(self, org_id: UUID) -> Organization | None:
        row = await self._session.get(OrganizationRow, org_id)
        if row is None:
            return None
        members = [Membership(m.user_id, Role(m.role)) for m in row.memberships]
        return Organization.reconstitute(row.id, row.name, Slug(row.slug), members)


class SqlAlchemyWorkflowRunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, run: WorkflowRun) -> None:
        self._session.add(
            WorkflowRunRow(
                id=run.id,
                project_id=run.project_id,
                graph_name=run.graph_name,
                status=run.status.value,
                error=run.error,
            )
        )

    async def get(self, run_id: UUID) -> WorkflowRun | None:
        row = await self._session.get(WorkflowRunRow, run_id)
        if row is None:
            return None
        return WorkflowRun.reconstitute(
            row.id, row.project_id, row.graph_name, WorkflowStatus(row.status), row.error
        )

    async def update(self, run: WorkflowRun) -> None:
        row = await self._session.get(WorkflowRunRow, run.id)
        if row is None:
            await self.add(run)
            return
        row.status = run.status.value
        row.error = run.error
