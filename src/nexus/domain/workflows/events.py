"""Domain events emitted by the workflow aggregate."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from nexus.domain.shared.events import DomainEvent


@dataclass(frozen=True, slots=True)
class WorkflowRunStarted(DomainEvent):
    run_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class WorkflowRunFinished(DomainEvent):
    run_id: UUID | None = None
    status: str = ""
