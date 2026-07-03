"""Project entity: a workspace within an organization that owns workflows."""

from __future__ import annotations

from uuid import UUID

from nexus.domain.identity.value_objects import Slug
from nexus.domain.shared.entity import Entity, new_id


class Project(Entity[UUID]):
    def __init__(self, entity_id: UUID, organization_id: UUID, name: str, slug: Slug):
        super().__init__(entity_id)
        self.organization_id = organization_id
        self.name = name
        self._slug = slug

    @classmethod
    def create(cls, organization_id: UUID, name: str, slug: Slug) -> Project:
        return cls(new_id(), organization_id, name, slug)

    @property
    def slug(self) -> Slug:
        return self._slug
