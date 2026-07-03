"""Workflow endpoints (require authentication)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from nexus.application.workflows.dtos import StartWorkflowCommand, WorkflowRunView
from nexus.interface.http.dependencies import CurrentUser, WorkflowServiceDep

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post("", response_model=WorkflowRunView, status_code=status.HTTP_201_CREATED)
async def start_workflow(
    cmd: StartWorkflowCommand, service: WorkflowServiceDep, _user: CurrentUser
) -> WorkflowRunView:
    return await service.start(cmd)


@router.get("/{run_id}", response_model=WorkflowRunView)
async def get_workflow(
    run_id: UUID, service: WorkflowServiceDep, _user: CurrentUser
) -> WorkflowRunView:
    return await service.get(run_id)
