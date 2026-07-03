"""Health endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_request_id_header_present(client: TestClient) -> None:
    response = client.get("/health")
    assert response.headers.get("X-Request-ID")
