"""In-memory repositories and Unit of Work.

The fast test/dev double. Implements the same repository and UoW ports as the
SQLAlchemy adapters (Phase 4), so use cases are identical against either.
"""

from __future__ import annotations

from types import TracebackType
from uuid import UUID

from nexus.application.ports.repository import (
    OrganizationRepository,
    UserRepository,
    WorkflowRunRepository,
)
from nexus.domain.identity.organization import Organization
from nexus.domain.identity.user import User
from nexus.domain.workflows.run import WorkflowRun


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._by_id: dict[UUID, User] = {}

    async def add(self, user: User) -> None:
        self._by_id[user.id] = user

    async def get(self, user_id: UUID) -> User | None:
        return self._by_id.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        return next((u for u in self._by_id.values() if u.email.value == normalized), None)


class InMemoryOrganizationRepository:
    def __init__(self) -> None:
        self._by_id: dict[UUID, Organization] = {}

    async def add(self, org: Organization) -> None:
        self._by_id[org.id] = org

    async def get(self, org_id: UUID) -> Organization | None:
        return self._by_id.get(org_id)


class InMemoryWorkflowRunRepository:
    def __init__(self) -> None:
        self._by_id: dict[UUID, WorkflowRun] = {}

    async def add(self, run: WorkflowRun) -> None:
        self._by_id[run.id] = run

    async def get(self, run_id: UUID) -> WorkflowRun | None:
        return self._by_id.get(run_id)

    async def update(self, run: WorkflowRun) -> None:
        self._by_id[run.id] = run


class InMemoryUnitOfWork:
    """Non-durable UoW. ``commit``/``rollback`` are no-ops over shared dicts."""

    def __init__(self) -> None:
        self.users: UserRepository = InMemoryUserRepository()
        self.organizations: OrganizationRepository = InMemoryOrganizationRepository()
        self.workflow_runs: WorkflowRunRepository = InMemoryWorkflowRunRepository()
        self.committed = False

    async def __aenter__(self) -> InMemoryUnitOfWork:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc is not None:
            await self.rollback()

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.committed = False
