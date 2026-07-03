"""SQLAlchemy Unit of Work: one transaction per ``async with`` block."""

from __future__ import annotations

from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from nexus.application.ports.repository import (
    OrganizationRepository,
    UserRepository,
    WorkflowRunRepository,
)
from nexus.infrastructure.adapters.persistence.sqlalchemy.repositories import (
    SqlAlchemyOrganizationRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyWorkflowRunRepository,
)


class SqlAlchemyUnitOfWork:
    users: UserRepository
    organizations: OrganizationRepository
    workflow_runs: WorkflowRunRepository

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: AsyncSession | None = None

    async def __aenter__(self) -> SqlAlchemyUnitOfWork:
        self._session = self._session_factory()
        self.users = SqlAlchemyUserRepository(self._session)
        self.organizations = SqlAlchemyOrganizationRepository(self._session)
        self.workflow_runs = SqlAlchemyWorkflowRunRepository(self._session)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        assert self._session is not None
        if exc is not None:
            await self.rollback()
        await self._session.close()

    async def commit(self) -> None:
        assert self._session is not None
        await self._session.commit()

    async def rollback(self) -> None:
        assert self._session is not None
        await self._session.rollback()
