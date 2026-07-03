"""Model provider port and its data types (ADR-0003).

Agent/business code depends only on this port. Adapters (LiteLLM, echo) implement it;
the router composes a primary and a fallback provider.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass(frozen=True, slots=True)
class CompletionRequest:
    messages: list[ChatMessage]
    model: str | None = None
    temperature: float = 0.7
    max_tokens: int | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class CompletionResponse:
    content: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class ModelProvider(Protocol):
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Produce a completion for the given chat messages."""
        ...
