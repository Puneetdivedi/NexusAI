"""Repository ports for aggregate persistence."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from nexus.domain.identity.organization import Organization
from nexus.domain.identity.user import User
from nexus.domain.workflows.run import WorkflowRun


class UserRepository(Protocol):
    async def add(self, user: User) -> None: ...
    async def get(self, user_id: UUID) -> User | None: ...
    async def get_by_email(self, email: str) -> User | None: ...


class OrganizationRepository(Protocol):
    async def add(self, org: Organization) -> None: ...
    async def get(self, org_id: UUID) -> Organization | None: ...


class WorkflowRunRepository(Protocol):
    async def add(self, run: WorkflowRun) -> None: ...
    async def get(self, run_id: UUID) -> WorkflowRun | None: ...
    async def update(self, run: WorkflowRun) -> None: ...
