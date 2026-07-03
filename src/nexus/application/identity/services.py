"""Identity use cases: registration, login, organization management.

Orchestrates domain aggregates and ports (Unit of Work, hashing, tokens) without
depending on any framework or adapter.
"""

from __future__ import annotations

from uuid import UUID

from nexus.application.errors import (
    AuthenticationFailedError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from nexus.application.identity.dtos import (
    CreateOrganizationCommand,
    LoginCommand,
    OrganizationView,
    RegisterUserCommand,
    TokenView,
    UserView,
)
from nexus.application.ports.auth import PasswordHasher, TokenService
from nexus.application.ports.unit_of_work import UnitOfWork
from nexus.domain.identity.organization import Organization
from nexus.domain.identity.roles import Permission, Role
from nexus.domain.identity.user import User
from nexus.domain.identity.value_objects import Email, Slug


class IdentityService:
    def __init__(
        self,
        uow: UnitOfWork,
        hasher: PasswordHasher,
        tokens: TokenService,
    ) -> None:
        self._uow = uow
        self._hasher = hasher
        self._tokens = tokens

    async def register_user(self, cmd: RegisterUserCommand) -> UserView:
        email = Email(cmd.email)
        async with self._uow as uow:
            if await uow.users.get_by_email(email.value) is not None:
                raise ConflictError("A user with that email already exists")
            user = User.register(email, cmd.display_name, self._hasher.hash(cmd.password))
            await uow.users.add(user)
            await uow.commit()
        return self._to_view(user)

    async def login(self, cmd: LoginCommand) -> TokenView:
        async with self._uow as uow:
            user = await uow.users.get_by_email(cmd.email.strip().lower())
        if user is None or user.password_hash is None:
            raise AuthenticationFailedError("Invalid credentials")
        if not user.is_active:
            raise AuthenticationFailedError("Account is inactive")
        if not self._hasher.verify(cmd.password, user.password_hash):
            raise AuthenticationFailedError("Invalid credentials")
        token = self._tokens.issue(user.id, user.email.value)
        return TokenView(access_token=token.token, expires_at=token.expires_at)

    async def create_organization(self, cmd: CreateOrganizationCommand) -> OrganizationView:
        async with self._uow as uow:
            if await uow.users.get(cmd.owner_id) is None:
                raise NotFoundError("Owner user does not exist")
            org = Organization.create(cmd.name, Slug(cmd.slug), owner_id=cmd.owner_id)
            await uow.organizations.add(org)
            await uow.commit()
        return self._org_view(org)

    async def add_member(
        self, actor_id: UUID, org_id: UUID, user_id: UUID, role: Role
    ) -> OrganizationView:
        async with self._uow as uow:
            org = await uow.organizations.get(org_id)
            if org is None:
                raise NotFoundError("Organization not found")
            self._require(org, actor_id, Permission.ORG_MANAGE)
            if await uow.users.get(user_id) is None:
                raise NotFoundError("User to add does not exist")
            org.add_member(user_id, role)
            # Re-persist the aggregate (add() upserts membership rows for this org).
            await uow.organizations.add(org)
            await uow.commit()
        return self._org_view(org)

    @staticmethod
    def _require(org: Organization, actor_id: UUID, permission: Permission) -> None:
        member = org.member(actor_id)
        if member is None or not member.can(permission):
            raise PermissionDeniedError(f"Actor lacks permission {permission.value}")

    @staticmethod
    def _to_view(user: User) -> UserView:
        return UserView(
            id=user.id,
            email=user.email.value,
            display_name=user.display_name,
            is_active=user.is_active,
        )

    @staticmethod
    def _org_view(org: Organization) -> OrganizationView:
        return OrganizationView(
            id=org.id, name=org.name, slug=org.slug.value, member_count=len(org.members)
        )
