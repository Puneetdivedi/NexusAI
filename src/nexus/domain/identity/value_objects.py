"""Value objects for the identity aggregate.

Value objects are immutable and compared by value. They validate themselves on
construction, so an invalid value object can never exist.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from nexus.domain.shared.errors import InvariantViolation

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass(frozen=True, slots=True)
class Email:
    """A syntactically valid, normalized email address."""

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not _EMAIL_RE.match(normalized):
            raise InvariantViolation(f"Invalid email address: {self.value!r}")
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True)
class Slug:
    """A URL-safe identifier: lowercase alphanumerics separated by single hyphens."""

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not _SLUG_RE.match(normalized):
            raise InvariantViolation(f"Invalid slug: {self.value!r}")
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
