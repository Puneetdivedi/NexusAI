"""Domain-level error hierarchy.

These errors express violations of business rules. They are framework-agnostic;
outer layers translate them into transport-specific responses (e.g. HTTP status codes).
"""

from __future__ import annotations


class DomainError(Exception):
    """Base class for all domain rule violations."""


class InvariantViolation(DomainError):
    """Raised when an entity would be left in an invalid state."""
