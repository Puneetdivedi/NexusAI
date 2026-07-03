"""FastAPI dependency providers.

Pulls the composition root off ``app.state`` and constructs per-request services and
the authenticated principal.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials

from nexus.application.identity.services import IdentityService
from nexus.application.ports.auth import AuthenticatedUser
from nexus.application.workflows.services import WorkflowService
from nexus.interface.http.container import Container
from nexus.interface.http.security import bearer_scheme


def get_container(request: Request) -> Container:
    container: Container = request.app.state.container
    return container


ContainerDep = Annotated[Container, Depends(get_container)]


def get_identity_service(container: ContainerDep) -> IdentityService:
    return IdentityService(container.uow_factory(), container.hasher, container.tokens)


def get_workflow_service(container: ContainerDep) -> WorkflowService:
    return WorkflowService(container.uow_factory(), container.orchestrator)


def get_current_user(
    container: ContainerDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> AuthenticatedUser:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    try:
        return container.auth_provider.authenticate(credentials.credentials)
    except Exception as exc:  # noqa: BLE001 - any auth failure is a 401
        raise HTTPException(status_code=401, detail="Invalid token") from exc


IdentityServiceDep = Annotated[IdentityService, Depends(get_identity_service)]
WorkflowServiceDep = Annotated[WorkflowService, Depends(get_workflow_service)]
CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
