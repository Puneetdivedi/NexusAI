"""Execution policies for agent runs."""

from __future__ import annotations

from dataclasses import dataclass

from nexus.domain.shared.errors import InvariantViolation


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Exponential-backoff retry configuration."""

    max_attempts: int = 3
    base_delay_seconds: float = 0.1

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise InvariantViolation("max_attempts must be >= 1")
        if self.base_delay_seconds < 0:
            raise InvariantViolation("base_delay_seconds must be >= 0")

    def delay_for(self, attempt: int) -> float:
        """Backoff delay before the given 1-based attempt number."""
        return self.base_delay_seconds * (2.0 ** (attempt - 1))
