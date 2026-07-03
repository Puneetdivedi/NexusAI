"""LiteLLM-backed model provider (production).

Presents one interface across Claude/OpenAI/etc. The ``litellm`` import is deferred to
call time so this module imports without the optional dependency installed.
"""

from __future__ import annotations

from nexus.application.ports.model_provider import (
    CompletionRequest,
    CompletionResponse,
)


class LiteLLMProvider:
    def __init__(self, default_model: str) -> None:
        self._default_model = default_model

    async def complete(self, request: CompletionRequest) -> CompletionResponse:  # pragma: no cover
        import litellm

        model = request.model or self._default_model
        response = await litellm.acompletion(
            model=model,
            messages=[{"role": m.role, "content": m.content} for m in request.messages],
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        choice = response["choices"][0]["message"]["content"]
        usage = response.get("usage", {})
        return CompletionResponse(
            content=choice,
            model=model,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
        )
