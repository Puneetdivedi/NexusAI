"""Model router: primary provider with automatic fallback (ADR-0003).

Implements the ``ModelProvider`` port by delegating to a primary provider and, on
failure, a fallback. Callers see a single provider.
"""

from __future__ import annotations

import logging

from nexus.application.ports.model_provider import (
    CompletionRequest,
    CompletionResponse,
    ModelProvider,
)

logger = logging.getLogger(__name__)


class ModelRouter:
    def __init__(self, primary: ModelProvider, fallback: ModelProvider | None = None) -> None:
        self._primary = primary
        self._fallback = fallback

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        try:
            return await self._primary.complete(request)
        except Exception:
            if self._fallback is None:
                raise
            logger.warning("Primary model provider failed; routing to fallback", exc_info=True)
            return await self._fallback.complete(request)
