"""Data-transfer objects for identity use cases (application boundary)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class RegisterUserCommand(BaseModel):
    email: str
    display_name: str
    password: str


class LoginCommand(BaseModel):
    email: str
    password: str


class UserView(BaseModel):
    id: UUID
    email: str
    display_name: str
    is_active: bool


class TokenView(BaseModel):
    access_token: str
    expires_at: datetime
    token_type: str = "bearer"


class CreateOrganizationCommand(BaseModel):
    name: str
    slug: str
    owner_id: UUID


class OrganizationView(BaseModel):
    id: UUID
    name: str
    slug: str
    member_count: int
