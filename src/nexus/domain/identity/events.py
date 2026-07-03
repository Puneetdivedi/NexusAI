"""Domain events emitted by the identity aggregate."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from nexus.domain.shared.events import DomainEvent


@dataclass(frozen=True, slots=True)
class UserRegistered(DomainEvent):
    user_id: UUID | None = None
    email: str = ""


@dataclass(frozen=True, slots=True)
class MemberAddedToOrganization(DomainEvent):
    organization_id: UUID | None = None
    user_id: UUID | None = None
    role: str = ""
