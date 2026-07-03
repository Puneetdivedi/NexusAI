"""LangGraph-backed orchestrator with a Postgres checkpointer (ADR-0002, production).

Implements the ``WorkflowOrchestrator`` port with durable, resumable execution. The
``langgraph`` imports are deferred so this module loads without the optional dependency;
graph execution is exercised in integration environments where LangGraph and Postgres
are available.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from nexus.application.workflows.ports import UnknownGraphError

GraphBuilder = Callable[[], Any]


class LangGraphOrchestrator:
    def __init__(
        self,
        graph_builders: dict[str, GraphBuilder],
        checkpointer_dsn: str | None = None,
    ) -> None:
        self._builders = dict(graph_builders)
        self._checkpointer_dsn = checkpointer_dsn

    async def run(
        self, graph_name: str, inputs: dict[str, Any]
    ) -> dict[str, Any]:  # pragma: no cover
        if graph_name not in self._builders:
            raise UnknownGraphError(f"No graph registered as {graph_name!r}")

        from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

        compiled = self._builders[graph_name]()
        if self._checkpointer_dsn:
            async with AsyncPostgresSaver.from_conn_string(self._checkpointer_dsn) as saver:
                await saver.setup()
                app = compiled.compile(checkpointer=saver)
                result: dict[str, Any] = await app.ainvoke(inputs)
                return result
        app = compiled.compile()
        result = await app.ainvoke(inputs)
        return dict(result)
