"""WorkflowRun aggregate root: a single durable execution of a workflow graph."""

from __future__ import annotations

from uuid import UUID

from nexus.domain.shared.entity import Entity, new_id
from nexus.domain.shared.errors import InvariantViolation
from nexus.domain.shared.events import DomainEvent
from nexus.domain.workflows.events import WorkflowRunFinished, WorkflowRunStarted
from nexus.domain.workflows.status import WorkflowStatus, can_transition, is_terminal


class WorkflowRun(Entity[UUID]):
    """Tracks the lifecycle and result of one workflow execution.

    Enforces the status state machine and records domain events for the
    application layer to publish after persistence.
    """

    def __init__(self, entity_id: UUID, project_id: UUID, graph_name: str):
        super().__init__(entity_id)
        self.project_id = project_id
        self.graph_name = graph_name
        self._status = WorkflowStatus.PENDING
        self._error: str | None = None
        self._events: list[DomainEvent] = []

    @classmethod
    def create(cls, project_id: UUID, graph_name: str) -> WorkflowRun:
        return cls(new_id(), project_id, graph_name)

    @classmethod
    def reconstitute(
        cls,
        entity_id: UUID,
        project_id: UUID,
        graph_name: str,
        status: WorkflowStatus,
        error: str | None,
    ) -> WorkflowRun:
        """Rebuild a run from persisted state without replaying the state machine."""
        run = cls(entity_id, project_id, graph_name)
        run._status = status
        run._error = error
        return run

    @property
    def status(self) -> WorkflowStatus:
        return self._status

    @property
    def error(self) -> str | None:
        return self._error

    def start(self) -> None:
        self._transition(WorkflowStatus.RUNNING)
        self._events.append(WorkflowRunStarted(run_id=self.id))

    def succeed(self) -> None:
        self._transition(WorkflowStatus.SUCCEEDED)
        self._events.append(WorkflowRunFinished(run_id=self.id, status=self._status.value))

    def fail(self, error: str) -> None:
        self._transition(WorkflowStatus.FAILED)
        self._error = error
        self._events.append(WorkflowRunFinished(run_id=self.id, status=self._status.value))

    def cancel(self) -> None:
        self._transition(WorkflowStatus.CANCELLED)
        self._events.append(WorkflowRunFinished(run_id=self.id, status=self._status.value))

    def pull_events(self) -> tuple[DomainEvent, ...]:
        """Return and clear buffered domain events."""
        events = tuple(self._events)
        self._events.clear()
        return events

    def _transition(self, dst: WorkflowStatus) -> None:
        if is_terminal(self._status):
            raise InvariantViolation(f"Run is already in terminal state {self._status.value}")
        if not can_transition(self._status, dst):
            raise InvariantViolation(f"Illegal transition {self._status.value} -> {dst.value}")
        self._status = dst
