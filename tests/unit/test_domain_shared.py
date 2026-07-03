"""Tests for the shared-kernel base types."""

from uuid import uuid4

from nexus.domain.shared import DomainError, Entity
from nexus.domain.shared.entity import new_id


class _User(Entity[str]):
    def __init__(self, entity_id: str, name: str) -> None:
        super().__init__(entity_id)
        self.name = name


class _Order(Entity[str]):
    pass


def test_identity_equality_ignores_attributes() -> None:
    a = _User("u-1", "Alice")
    b = _User("u-1", "Alice renamed")
    assert a == b
    assert hash(a) == hash(b)


def test_different_ids_are_not_equal() -> None:
    assert _User("u-1", "Alice") != _User("u-2", "Alice")


def test_same_id_different_type_not_equal() -> None:
    assert _User("x", "n") != _Order("x")


def test_new_id_is_unique() -> None:
    assert new_id() != new_id()


def test_domain_error_is_exception() -> None:
    assert issubclass(DomainError, Exception)


def test_id_property_exposes_identifier() -> None:
    ident = str(uuid4())
    assert _Order(ident).id == ident
