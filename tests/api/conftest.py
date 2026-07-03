"""Fixtures for HTTP API tests."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from nexus.interface.http.app import create_app
from nexus.interface.http.container import build_test_container


@pytest.fixture
def client() -> Iterator[TestClient]:
    app = create_app(build_test_container())
    with TestClient(app) as test_client:
        yield test_client
