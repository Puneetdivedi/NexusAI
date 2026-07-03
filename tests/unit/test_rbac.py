"""Tests for the RBAC permission mapping."""

from nexus.domain.identity.roles import Permission, Role, permissions_for, role_has


def test_owner_has_all_permissions() -> None:
    assert permissions_for(Role.OWNER) == frozenset(Permission)


def test_viewer_is_read_only() -> None:
    assert role_has(Role.VIEWER, Permission.PROJECT_READ)
    assert not role_has(Role.VIEWER, Permission.PROJECT_WRITE)
    assert not role_has(Role.VIEWER, Permission.WORKFLOW_RUN)


def test_member_can_run_but_not_manage_org() -> None:
    assert role_has(Role.MEMBER, Permission.WORKFLOW_RUN)
    assert not role_has(Role.MEMBER, Permission.ORG_MANAGE)


def test_admin_cannot_manage_org() -> None:
    assert not role_has(Role.ADMIN, Permission.ORG_MANAGE)
    assert role_has(Role.ADMIN, Permission.TEAM_MANAGE)
