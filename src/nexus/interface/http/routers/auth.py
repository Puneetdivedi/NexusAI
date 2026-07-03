"""Authentication endpoints: register and login."""

from __future__ import annotations

from fastapi import APIRouter, status

from nexus.application.identity.dtos import (
    LoginCommand,
    RegisterUserCommand,
    TokenView,
    UserView,
)
from nexus.interface.http.dependencies import IdentityServiceDep

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserView, status_code=status.HTTP_201_CREATED)
async def register(cmd: RegisterUserCommand, service: IdentityServiceDep) -> UserView:
    return await service.register_user(cmd)


@router.post("/login", response_model=TokenView)
async def login(cmd: LoginCommand, service: IdentityServiceDep) -> TokenView:
    return await service.login(cmd)
