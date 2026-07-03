"""Tests for the research workflow graph and its orchestration."""

from __future__ import annotations

import pytest

from nexus.infrastructure.adapters.llm.echo_provider import EchoModelProvider
from nexus.infrastructure.adapters.workflow.graphs.research import make_research_graph
from nexus.infrastructure.adapters.workflow.in_process import InProcessOrchestrator


async def test_research_graph_produces_plan_and_summary() -> None:
    graph = make_research_graph(EchoModelProvider())
    result = await graph({"query": "state of fusion energy"})
    assert result["query"] == "state of fusion energy"
    assert result["plan"].startswith("echo:")
    assert result["summary"].startswith("echo:")


async def test_research_graph_requires_query() -> None:
    graph = make_research_graph(EchoModelProvider())
    with pytest.raises(ValueError):
        await graph({})


async def test_orchestrator_runs_registered_research_graph() -> None:
    orch = InProcessOrchestrator({"research": make_research_graph(EchoModelProvider())})
    result = await orch.run("research", {"query": "quantum"})
    assert "summary" in result
