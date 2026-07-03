"""Async retry helper driven by a domain ``RetryPolicy``."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

from nexus.domain.agents.policies import RetryPolicy


async def retry_async[T](
    operation: Callable[[], Awaitable[T]],
    policy: RetryPolicy,
    *,
    retry_on: tuple[type[Exception], ...] = (Exception,),
) -> T:
    """Run ``operation``, retrying on ``retry_on`` up to ``policy.max_attempts`` times."""
    last_error: Exception | None = None
    for attempt in range(1, policy.max_attempts + 1):
        try:
            return await operation()
        except retry_on as exc:
            last_error = exc
            if attempt < policy.max_attempts:
                await asyncio.sleep(policy.delay_for(attempt))
    assert last_error is not None
    raise last_error
