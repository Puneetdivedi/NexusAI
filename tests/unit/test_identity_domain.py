"""Tests for the identity domain aggregates and value objects."""

import pytest

from nexus.domain.identity.organization import Organization
from nexus.domain.identity.roles import Role
from nexus.domain.identity.team import Team
from nexus.domain.identity.user import User
from nexus.domain.identity.value_objects import Email, Slug
from nexus.domain.shared.entity import new_id
from nexus.domain.shared.errors import InvariantViolation


def test_email_normalizes_and_validates() -> None:
    assert Email("  Alice@Example.COM ").value == "alice@example.com"
    with pytest.raises(InvariantViolation):
        Email("not-an-email")


def test_slug_validation() -> None:
    assert Slug("my-team").value == "my-team"
    with pytest.raises(InvariantViolation):
        Slug("Not A Slug")


def test_user_register_is_active() -> None:
    u = User.register(Email("a@b.co"), "Alice")
    assert u.is_active
    u.deactivate()
    assert not u.is_active


def test_org_creator_becomes_owner() -> None:
    owner = new_id()
    org = Organization.create("Acme", Slug("acme"), owner_id=owner)
    assert org.member(owner).role is Role.OWNER


def test_cannot_add_same_member_twice() -> None:
    org = Organization.create("Acme", Slug("acme"), owner_id=new_id())
    uid = new_id()
    org.add_member(uid, Role.MEMBER)
    with pytest.raises(InvariantViolation):
        org.add_member(uid, Role.VIEWER)


def test_last_owner_cannot_be_demoted() -> None:
    owner = new_id()
    org = Organization.create("Acme", Slug("acme"), owner_id=owner)
    with pytest.raises(InvariantViolation):
        org.change_role(owner, Role.ADMIN)


def test_second_owner_allows_demotion() -> None:
    owner = new_id()
    org = Organization.create("Acme", Slug("acme"), owner_id=owner)
    other = new_id()
    org.add_member(other, Role.OWNER)
    org.change_role(owner, Role.ADMIN)
    assert org.member(owner).role is Role.ADMIN


def test_team_membership() -> None:
    team = Team.create(new_id(), "Core", Slug("core"))
    uid = new_id()
    team.add(uid)
    assert uid in team.member_ids
    team.remove(uid)
    assert uid not in team.member_ids
