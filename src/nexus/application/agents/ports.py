"""Ports for the agent runtime."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Tool(Protocol):
    """A callable capability an agent may use.

    Kept intentionally simple (string in, string out) so tools are trivial to test and
    register; structured arguments can be JSON-encoded by callers.
    """

    name: str
    description: str

    async def run(self, argument: str) -> str: ...
