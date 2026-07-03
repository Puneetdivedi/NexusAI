"""Workflow orchestration port (ADR-0002).

The engine (LangGraph today, Temporal later) sits behind this port so the workflow
use cases never import an orchestration SDK.
"""

from __future__ import annotations

from typing import Any, Protocol


class WorkflowOrchestrator(Protocol):
    async def run(self, graph_name: str, inputs: dict[str, Any]) -> dict[str, Any]:
        """Execute the named graph to completion and return its outputs."""
        ...


class UnknownGraphError(Exception):
    """Raised when no graph is registered under the requested name."""
