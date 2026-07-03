"""Tests for the echo provider and the primary/fallback model router."""

from __future__ import annotations

import pytest

from nexus.application.ports.model_provider import (
    ChatMessage,
    CompletionRequest,
    CompletionResponse,
)
from nexus.infrastructure.adapters.llm.echo_provider import EchoModelProvider
from nexus.infrastructure.adapters.llm.model_router import ModelRouter


def _req() -> CompletionRequest:
    return CompletionRequest(
        messages=[
            ChatMessage("system", "be terse"),
            ChatMessage("user", "hello world"),
        ]
    )


async def test_echo_provider_returns_last_user_message() -> None:
    resp = await EchoModelProvider().complete(_req())
    assert resp.content == "echo: hello world"
    assert resp.completion_tokens > 0


class _Boom:
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        raise RuntimeError("provider down")


async def test_router_uses_primary_when_healthy() -> None:
    router = ModelRouter(EchoModelProvider("primary"), EchoModelProvider("fallback"))
    resp = await router.complete(_req())
    assert resp.model == "primary"


async def test_router_falls_back_on_primary_failure() -> None:
    router = ModelRouter(_Boom(), EchoModelProvider("fallback"))
    resp = await router.complete(_req())
    assert resp.model == "fallback"


async def test_router_reraises_when_no_fallback() -> None:
    router = ModelRouter(_Boom())
    with pytest.raises(RuntimeError):
        await router.complete(_req())
