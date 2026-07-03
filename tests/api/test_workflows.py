"""Workflow endpoint tests (auth-protected)."""

from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

_USER = {"email": "a@b.co", "display_name": "Alice", "password": "hunter2"}


def _auth_header(client: TestClient) -> dict[str, str]:
    client.post("/auth/register", json=_USER)
    token = client.post(
        "/auth/login", json={"email": "a@b.co", "password": "hunter2"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_start_workflow_requires_auth(client: TestClient) -> None:
    response = client.post(
        "/workflows", json={"project_id": str(uuid4()), "graph_name": "echo"}
    )
    assert response.status_code == 401


def test_start_and_fetch_workflow(client: TestClient) -> None:
    headers = _auth_header(client)
    start = client.post(
        "/workflows",
        json={"project_id": str(uuid4()), "graph_name": "echo", "inputs": {"x": 1}},
        headers=headers,
    )
    assert start.status_code == 201
    body = start.json()
    assert body["status"] == "succeeded"
    assert body["outputs"]["echo"] == {"x": 1}

    fetched = client.get(f"/workflows/{body['id']}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["status"] == "succeeded"


def test_unknown_graph_is_recorded_as_failed(client: TestClient) -> None:
    headers = _auth_header(client)
    response = client.post(
        "/workflows",
        json={"project_id": str(uuid4()), "graph_name": "does-not-exist"},
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["status"] == "failed"
