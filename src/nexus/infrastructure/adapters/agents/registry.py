"""In-memory registry of agent definitions."""

from __future__ import annotations

from nexus.domain.agents.definition import AgentDefinition


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, AgentDefinition] = {}

    def register(self, definition: AgentDefinition) -> None:
        self._agents[definition.name] = definition

    def get(self, name: str) -> AgentDefinition | None:
        return self._agents.get(name)

    def all(self) -> tuple[AgentDefinition, ...]:
        return tuple(self._agents.values())
