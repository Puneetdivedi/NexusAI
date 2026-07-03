"""User aggregate root."""

from __future__ import annotations

from uuid import UUID

from nexus.domain.identity.value_objects import Email
from nexus.domain.shared.entity import Entity, new_id


class User(Entity[UUID]):
    """A person who can authenticate and act within organizations."""

    def __init__(self, entity_id: UUID, email: Email, display_name: str, *, is_active: bool = True):
        super().__init__(entity_id)
        self._email = email
        self.display_name = display_name
        self._is_active = is_active

    @classmethod
    def register(cls, email: Email, display_name: str) -> User:
        """Factory for a brand-new, active user."""
        return cls(new_id(), email, display_name)

    @property
    def email(self) -> Email:
        return self._email

    @property
    def is_active(self) -> bool:
        return self._is_active

    def deactivate(self) -> None:
        self._is_active = False

    def reactivate(self) -> None:
        self._is_active = True
