"""Shared test fixtures.

Integration tests run against in-memory SQLite by default (no Docker required). Set
``NEXUS_TEST_DATABASE_URL`` to a ``postgresql+asyncpg://`` URL to verify against the
Docker Compose Postgres service instead.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from nexus.infrastructure.adapters.persistence.sqlalchemy import models  # noqa: F401
from nexus.infrastructure.adapters.persistence.sqlalchemy.base import Base

TEST_DB_URL = os.environ.get("NEXUS_TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")


@pytest_asyncio.fixture
async def session_factory() -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    if TEST_DB_URL.startswith("sqlite"):
        # StaticPool keeps a single connection so the in-memory DB persists across sessions.
        engine = create_async_engine(
            TEST_DB_URL,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    else:
        engine = create_async_engine(TEST_DB_URL)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        yield async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    finally:
        await engine.dispose()
