"""Shared kernel: base types reused across domain aggregates."""

from nexus.domain.shared.entity import Entity
from nexus.domain.shared.errors import DomainError

__all__ = ["Entity", "DomainError"]
