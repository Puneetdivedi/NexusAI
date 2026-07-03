"""In-process orchestrator: runs registered async graph callables directly.

Implements the ``WorkflowOrchestrator`` port. Suitable for development and tests; the
LangGraph adapter (Phase 9) implements the same port for durable execution.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from nexus.application.workflows.ports import UnknownGraphError

Graph = Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]


class InProcessOrchestrator:
    def __init__(self, graphs: dict[str, Graph] | None = None) -> None:
        self._graphs: dict[str, Graph] = dict(graphs or {})

    def register(self, name: str, graph: Graph) -> None:
        self._graphs[name] = graph

    async def run(self, graph_name: str, inputs: dict[str, Any]) -> dict[str, Any]:
        try:
            graph = self._graphs[graph_name]
        except KeyError as exc:
            raise UnknownGraphError(f"No graph registered as {graph_name!r}") from exc
        return await graph(inputs)


async def echo_graph(inputs: dict[str, Any]) -> dict[str, Any]:
    """Trivial default graph used for smoke-testing the workflow pipeline."""
    return {"echo": inputs}
