"""DTOs for workflow use cases."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class StartWorkflowCommand(BaseModel):
    project_id: UUID
    graph_name: str
    inputs: dict[str, Any] = Field(default_factory=dict)


class WorkflowRunView(BaseModel):
    id: UUID
    graph_name: str
    status: str
    error: str | None = None
    outputs: dict[str, Any] = Field(default_factory=dict)
