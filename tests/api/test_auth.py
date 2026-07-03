"""Auth endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

_USER = {"email": "a@b.co", "display_name": "Alice", "password": "hunter2"}


def test_register_returns_created_user(client: TestClient) -> None:
    response = client.post("/auth/register", json=_USER)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "a@b.co"
    assert "password" not in body


def test_register_then_login(client: TestClient) -> None:
    client.post("/auth/register", json=_USER)
    response = client.post("/auth/login", json={"email": "a@b.co", "password": "hunter2"})
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_duplicate_registration_returns_409(client: TestClient) -> None:
    client.post("/auth/register", json=_USER)
    response = client.post("/auth/register", json=_USER)
    assert response.status_code == 409
    assert response.json()["error"]["type"] == "ConflictError"


def test_login_with_bad_password_returns_401(client: TestClient) -> None:
    client.post("/auth/register", json=_USER)
    response = client.post("/auth/login", json={"email": "a@b.co", "password": "wrong"})
    assert response.status_code == 401
