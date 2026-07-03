"""Tests for agent definitions, retry policy, retry helper, and the runtime."""

from __future__ import annotations

import pytest

from nexus.application.agents.retry import retry_async
from nexus.application.agents.runtime import AgentRuntime
from nexus.domain.agents.definition import AgentDefinition
from nexus.domain.agents.policies import RetryPolicy
from nexus.domain.shared.errors import InvariantViolation
from nexus.infrastructure.adapters.agents.registry import AgentRegistry
from nexus.infrastructure.adapters.agents.tools import UppercaseTool, WordCountTool
from nexus.infrastructure.adapters.llm.echo_provider import EchoModelProvider

_FAST = RetryPolicy(max_attempts=3, base_delay_seconds=0)


def test_definition_rejects_empty_fields() -> None:
    with pytest.raises(InvariantViolation):
        AgentDefinition(name=" ", system_prompt="x", model="echo-1")
    with pytest.raises(InvariantViolation):
        AgentDefinition(name="a", system_prompt="", model="echo-1")


def test_retry_policy_validation_and_backoff() -> None:
    with pytest.raises(InvariantViolation):
        RetryPolicy(max_attempts=0)
    policy = RetryPolicy(max_attempts=3, base_delay_seconds=0.5)
    assert policy.delay_for(1) == 0.5
    assert policy.delay_for(2) == 1.0


async def test_retry_async_succeeds_after_failures() -> None:
    attempts = {"n": 0}

    async def flaky() -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise RuntimeError("transient")
        return "ok"

    assert await retry_async(flaky, _FAST) == "ok"
    assert attempts["n"] == 3


async def test_retry_async_exhausts_and_raises() -> None:
    async def always_fails() -> str:
        raise ValueError("nope")

    with pytest.raises(ValueError):
        await retry_async(always_fails, _FAST)


async def test_runtime_runs_agent_against_model() -> None:
    runtime = AgentRuntime(EchoModelProvider(), policy=_FAST)
    definition = AgentDefinition(name="assistant", system_prompt="You are helpful.", model="echo-1")
    result = await runtime.run(definition, "hi there")
    assert result.output == "echo: hi there"
    assert result.total_tokens > 0


async def test_runtime_exposes_registered_tools() -> None:
    tools = {"uppercase": UppercaseTool(), "word_count": WordCountTool()}
    runtime = AgentRuntime(EchoModelProvider(), tools=tools)
    definition = AgentDefinition(
        name="a", system_prompt="p", model="echo-1", tool_names=("uppercase",)
    )
    available = runtime.tools_for(definition)
    assert [t.name for t in available] == ["uppercase"]
    assert await available[0].run("abc") == "ABC"


def test_registry_register_and_get() -> None:
    registry = AgentRegistry()
    definition = AgentDefinition(name="a", system_prompt="p", model="echo-1")
    registry.register(definition)
    assert registry.get("a") is definition
    assert registry.get("missing") is None
    assert len(registry.all()) == 1
