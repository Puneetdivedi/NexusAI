"""Base type for domain events.

Domain events record something meaningful that happened in the model. They are
immutable value objects carrying only primitive/owned data — no framework types.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """Marker base for all domain events.

    ``event_id`` gives each occurrence a unique identity so that consumers can
    deduplicate. Subclasses add their own frozen fields.
    """

    event_id: UUID = field(default_factory=uuid4)
