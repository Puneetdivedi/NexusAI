"""Team entity: a named group of users inside an organization."""

from __future__ import annotations

from uuid import UUID

from nexus.domain.identity.value_objects import Slug
from nexus.domain.shared.entity import Entity, new_id


class Team(Entity[UUID]):
    def __init__(self, entity_id: UUID, organization_id: UUID, name: str, slug: Slug):
        super().__init__(entity_id)
        self.organization_id = organization_id
        self.name = name
        self._slug = slug
        self._member_ids: set[UUID] = set()

    @classmethod
    def create(cls, organization_id: UUID, name: str, slug: Slug) -> Team:
        return cls(new_id(), organization_id, name, slug)

    @property
    def slug(self) -> Slug:
        return self._slug

    @property
    def member_ids(self) -> frozenset[UUID]:
        return frozenset(self._member_ids)

    def add(self, user_id: UUID) -> None:
        self._member_ids.add(user_id)

    def remove(self, user_id: UUID) -> None:
        self._member_ids.discard(user_id)
