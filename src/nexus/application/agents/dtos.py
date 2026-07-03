"""DTOs for agent runs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AgentResult:
    output: str
    model: str
    total_tokens: int
