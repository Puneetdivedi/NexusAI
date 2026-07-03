"""Deterministic echo model provider for development and tests.

Returns the last user message, optionally transformed. No network, no dependencies.
"""

from __future__ import annotations

from nexus.application.ports.model_provider import (
    CompletionRequest,
    CompletionResponse,
)


class EchoModelProvider:
    def __init__(self, model_name: str = "echo-1") -> None:
        self._model_name = model_name

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        last_user = next(
            (m.content for m in reversed(request.messages) if m.role == "user"),
            "",
        )
        content = f"echo: {last_user}"
        return CompletionResponse(
            content=content,
            model=request.model or self._model_name,
            prompt_tokens=sum(len(m.content.split()) for m in request.messages),
            completion_tokens=len(content.split()),
        )
