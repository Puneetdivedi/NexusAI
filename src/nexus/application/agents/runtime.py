"""Agent runtime: executes an agent definition against a model provider.

Single-turn completion with retry. Tool-calling loops build on this and the ``Tool``
port; the runtime exposes registered tools to callers.
"""

from __future__ import annotations

from nexus.application.agents.dtos import AgentResult
from nexus.application.agents.ports import Tool
from nexus.application.agents.retry import retry_async
from nexus.application.ports.model_provider import (
    ChatMessage,
    CompletionRequest,
    ModelProvider,
)
from nexus.domain.agents.definition import AgentDefinition
from nexus.domain.agents.policies import RetryPolicy


class AgentRuntime:
    def __init__(
        self,
        model: ModelProvider,
        tools: dict[str, Tool] | None = None,
        policy: RetryPolicy | None = None,
    ) -> None:
        self._model = model
        self._tools = tools or {}
        self._policy = policy or RetryPolicy()

    def tools_for(self, definition: AgentDefinition) -> list[Tool]:
        return [self._tools[name] for name in definition.tool_names if name in self._tools]

    async def run(self, definition: AgentDefinition, user_input: str) -> AgentResult:
        request = CompletionRequest(
            messages=[
                ChatMessage("system", definition.system_prompt),
                ChatMessage("user", user_input),
            ],
            model=definition.model,
        )
        response = await retry_async(lambda: self._model.complete(request), self._policy)
        return AgentResult(
            output=response.content,
            model=response.model,
            total_tokens=response.prompt_tokens + response.completion_tokens,
        )
