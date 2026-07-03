"""Agent definition value object."""

from __future__ import annotations

from dataclasses import dataclass, field

from nexus.domain.shared.errors import InvariantViolation


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    """An immutable description of an agent: its prompt, model, and allowed tools."""

    name: str
    system_prompt: str
    model: str
    tool_names: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvariantViolation("Agent name must not be empty")
        if not self.system_prompt.strip():
            raise InvariantViolation("Agent system prompt must not be empty")
