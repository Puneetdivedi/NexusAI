"""A multi-step research graph built on the ModelProvider port.

Steps: plan -> synthesize. Expressed as an in-process async callable so it runs under
the InProcessOrchestrator (dev/tests) and can be adapted to LangGraph nodes (prod).
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from nexus.application.ports.model_provider import (
    ChatMessage,
    CompletionRequest,
    ModelProvider,
)

Graph = Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]


def make_research_graph(model: ModelProvider) -> Graph:
    async def run(inputs: dict[str, Any]) -> dict[str, Any]:
        query = str(inputs.get("query", "")).strip()
        if not query:
            raise ValueError("research graph requires a non-empty 'query' input")

        plan = await model.complete(
            CompletionRequest(
                messages=[
                    ChatMessage("system", "Break the request into research steps."),
                    ChatMessage("user", query),
                ]
            )
        )
        summary = await model.complete(
            CompletionRequest(
                messages=[
                    ChatMessage("system", "Synthesize a concise answer from the plan."),
                    ChatMessage("user", f"Question: {query}\nPlan: {plan.content}"),
                ]
            )
        )
        return {"query": query, "plan": plan.content, "summary": summary.content}

    return run
