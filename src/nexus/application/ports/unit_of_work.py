"""Unit of Work port: transactional boundary around repositories."""

from __future__ import annotations

from types import TracebackType
from typing import Protocol

from nexus.application.ports.repository import (
    OrganizationRepository,
    UserRepository,
    WorkflowRunRepository,
)


class UnitOfWork(Protocol):
    users: UserRepository
    organizations: OrganizationRepository
    workflow_runs: WorkflowRunRepository

    async def __aenter__(self) -> UnitOfWork: ...
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
