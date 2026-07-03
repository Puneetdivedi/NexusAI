"""Workflow use cases: start a run and query its status.

Owns the run lifecycle (persist -> start -> execute -> succeed/fail -> persist) while
delegating actual graph execution to the ``WorkflowOrchestrator`` port.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from nexus.application.errors import NotFoundError
from nexus.application.ports.unit_of_work import UnitOfWork
from nexus.application.workflows.dtos import StartWorkflowCommand, WorkflowRunView
from nexus.application.workflows.ports import WorkflowOrchestrator
from nexus.domain.workflows.run import WorkflowRun


class WorkflowService:
    def __init__(self, uow: UnitOfWork, orchestrator: WorkflowOrchestrator) -> None:
        self._uow = uow
        self._orchestrator = orchestrator

    async def start(self, cmd: StartWorkflowCommand) -> WorkflowRunView:
        run = WorkflowRun.create(project_id=cmd.project_id, graph_name=cmd.graph_name)
        async with self._uow as uow:
            await uow.workflow_runs.add(run)
            await uow.commit()

        outputs: dict[str, Any] = {}
        run.start()
        try:
            outputs = await self._orchestrator.run(cmd.graph_name, cmd.inputs)
            run.succeed()
        except Exception as exc:  # noqa: BLE001 - failure is recorded on the aggregate
            run.fail(str(exc))

        async with self._uow as uow:
            await uow.workflow_runs.update(run)
            await uow.commit()
        return self._to_view(run, outputs)

    async def get(self, run_id: UUID) -> WorkflowRunView:
        async with self._uow as uow:
            run = await uow.workflow_runs.get(run_id)
        if run is None:
            raise NotFoundError("Workflow run not found")
        return self._to_view(run, {})

    @staticmethod
    def _to_view(run: WorkflowRun, outputs: dict[str, Any]) -> WorkflowRunView:
        return WorkflowRunView(
            id=run.id,
            graph_name=run.graph_name,
            status=run.status.value,
            error=run.error,
            outputs=outputs,
        )
