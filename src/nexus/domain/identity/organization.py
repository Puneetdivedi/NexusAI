"""Organization aggregate root and its membership entity."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from nexus.domain.identity.roles import Permission, Role, role_has
from nexus.domain.identity.value_objects import Slug
from nexus.domain.shared.entity import Entity, new_id
from nexus.domain.shared.errors import InvariantViolation


@dataclass(slots=True)
class Membership:
    """A user's role within an organization."""

    user_id: UUID
    role: Role

    def can(self, permission: Permission) -> bool:
        return role_has(self.role, permission)


class Organization(Entity[UUID]):
    """Top-level tenant. Owns teams, projects, and members."""

    def __init__(self, entity_id: UUID, name: str, slug: Slug):
        super().__init__(entity_id)
        self.name = name
        self._slug = slug
        self._members: dict[UUID, Membership] = {}

    @classmethod
    def create(cls, name: str, slug: Slug, owner_id: UUID) -> Organization:
        org = cls(new_id(), name, slug)
        org._members[owner_id] = Membership(owner_id, Role.OWNER)
        return org

    @classmethod
    def reconstitute(
        cls, entity_id: UUID, name: str, slug: Slug, members: list[Membership]
    ) -> Organization:
        """Rebuild an organization from persisted state (bypasses creation rules)."""
        org = cls(entity_id, name, slug)
        for member in members:
            org._members[member.user_id] = member
        return org

    @property
    def slug(self) -> Slug:
        return self._slug

    @property
    def members(self) -> tuple[Membership, ...]:
        return tuple(self._members.values())

    def add_member(self, user_id: UUID, role: Role) -> Membership:
        if user_id in self._members:
            raise InvariantViolation("User is already a member of this organization")
        membership = Membership(user_id, role)
        self._members[user_id] = membership
        return membership

    def change_role(self, user_id: UUID, role: Role) -> None:
        member = self._members.get(user_id)
        if member is None:
            raise InvariantViolation("User is not a member of this organization")
        if member.role is Role.OWNER and role is not Role.OWNER and self._owner_count() == 1:
            raise InvariantViolation("An organization must retain at least one owner")
        member.role = role

    def member(self, user_id: UUID) -> Membership | None:
        return self._members.get(user_id)

    def _owner_count(self) -> int:
        return sum(1 for m in self._members.values() if m.role is Role.OWNER)
