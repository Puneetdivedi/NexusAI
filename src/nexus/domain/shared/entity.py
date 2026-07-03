"""Base entity type for the shared kernel.

An entity has a stable identity: equality and hashing are based on its identifier,
not on its attribute values. Uses only the standard library to keep the domain
free of third-party dependencies.
"""

from __future__ import annotations

from typing import Generic, TypeVar
from uuid import UUID, uuid4

ID = TypeVar("ID")


class Entity(Generic[ID]):
    """An object defined by its identity rather than its attributes."""

    def __init__(self, entity_id: ID) -> None:
        self._id = entity_id

    @property
    def id(self) -> ID:
        return self._id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return NotImplemented
        return type(self) is type(other) and self._id == other._id

    def __hash__(self) -> int:
        return hash((type(self), self._id))

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self._id!r})"


def new_id() -> UUID:
    """Generate a fresh unique identifier for a new entity."""
    return uuid4()
