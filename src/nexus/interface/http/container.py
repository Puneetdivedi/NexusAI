"""Composition root: builds and holds the application's adapters and services.

This is the one place where concrete adapters are chosen and wired to ports. Swapping
an implementation (e.g. Auth0 for local JWT) happens here and nowhere else.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from nexus.application.ports.auth import AuthProvider, PasswordHasher, TokenService
from nexus.application.ports.model_provider import ModelProvider
from nexus.application.ports.unit_of_work import UnitOfWork
from nexus.application.workflows.ports import WorkflowOrchestrator
from nexus.infrastructure.adapters.llm.echo_provider import EchoModelProvider
from nexus.infrastructure.adapters.persistence.in_memory import InMemoryUnitOfWork
from nexus.infrastructure.adapters.persistence.sqlalchemy.engine import (
    create_engine,
    create_session_factory,
)
from nexus.infrastructure.adapters.persistence.sqlalchemy.unit_of_work import (
    SqlAlchemyUnitOfWork,
)
from nexus.infrastructure.adapters.security.jwt_token_service import JwtTokenService
from nexus.infrastructure.adapters.security.local_jwt_auth_provider import (
    LocalJwtAuthProvider,
)
from nexus.infrastructure.adapters.security.pbkdf2_hasher import Pbkdf2PasswordHasher
from nexus.infrastructure.adapters.system_clock import SystemClock
from nexus.infrastructure.adapters.workflow.graphs.research import make_research_graph
from nexus.infrastructure.adapters.workflow.in_process import InProcessOrchestrator, echo_graph
from nexus.infrastructure.config import Settings, get_settings


@dataclass
class Container:
    settings: Settings
    hasher: PasswordHasher
    tokens: TokenService
    auth_provider: AuthProvider
    model: ModelProvider
    orchestrator: WorkflowOrchestrator
    uow_factory: Callable[[], UnitOfWork]


def build_container(settings: Settings | None = None) -> Container:
    """Wire the production adapters from settings."""
    settings = settings or get_settings()
    clock = SystemClock()
    tokens = JwtTokenService(settings.jwt_secret, clock)
    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)

    model = EchoModelProvider(settings.model_primary)
    orchestrator = InProcessOrchestrator(
        {"echo": echo_graph, "research": make_research_graph(model)}
    )
    return Container(
        settings=settings,
        hasher=Pbkdf2PasswordHasher(),
        tokens=tokens,
        auth_provider=LocalJwtAuthProvider(tokens),
        model=model,
        orchestrator=orchestrator,
        uow_factory=lambda: SqlAlchemyUnitOfWork(session_factory),
    )


def build_test_container() -> Container:
    """Wire fast in-memory adapters, sharing one UoW so data persists across requests."""
    clock = SystemClock()
    tokens = JwtTokenService("test-secret", clock)
    shared_uow = InMemoryUnitOfWork()
    model = EchoModelProvider()
    orchestrator = InProcessOrchestrator(
        {"echo": echo_graph, "research": make_research_graph(model)}
    )
    return Container(
        settings=get_settings(),
        hasher=Pbkdf2PasswordHasher(iterations=1000),
        tokens=tokens,
        auth_provider=LocalJwtAuthProvider(tokens),
        model=model,
        orchestrator=orchestrator,
        uow_factory=lambda: shared_uow,
    )
