"""Role-based access control (RBAC) for the identity aggregate.

Roles are coarse bundles of fine-grained permissions. Authorization decisions are
made against permissions, never role names, so the mapping can evolve freely.
"""

from __future__ import annotations

from enum import StrEnum


class Permission(StrEnum):
    """Fine-grained capabilities checked at use-case boundaries."""

    ORG_MANAGE = "org:manage"
    TEAM_MANAGE = "team:manage"
    PROJECT_READ = "project:read"
    PROJECT_WRITE = "project:write"
    WORKFLOW_RUN = "workflow:run"
    WORKFLOW_READ = "workflow:read"


class Role(StrEnum):
    """Coarse role assigned to a member within an organization."""

    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


_ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.OWNER: frozenset(Permission),
    Role.ADMIN: frozenset(
        {
            Permission.TEAM_MANAGE,
            Permission.PROJECT_READ,
            Permission.PROJECT_WRITE,
            Permission.WORKFLOW_RUN,
            Permission.WORKFLOW_READ,
        }
    ),
    Role.MEMBER: frozenset(
        {
            Permission.PROJECT_READ,
            Permission.PROJECT_WRITE,
            Permission.WORKFLOW_RUN,
            Permission.WORKFLOW_READ,
        }
    ),
    Role.VIEWER: frozenset({Permission.PROJECT_READ, Permission.WORKFLOW_READ}),
}


def permissions_for(role: Role) -> frozenset[Permission]:
    """Return the set of permissions granted by ``role``."""
    return _ROLE_PERMISSIONS[role]


def role_has(role: Role, permission: Permission) -> bool:
    """True if ``role`` grants ``permission``."""
    return permission in _ROLE_PERMISSIONS[role]
