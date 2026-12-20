"""Fixtures for the API tests: every test gets a new game behind the HTTP endpoints."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.composition import admin_settings_from_env, get_admin_settings, get_game_service
from app.domain.game import Game
from app.main import app
from app.services.game_service import GameService
from tests.choosers import FirstCandidateChooser
from tests.repositories import FakeGameRepository


@pytest.fixture
def game_service() -> GameService:
    # Deterministic draws: always the first valid candidate, in registration order
    return GameService(FakeGameRepository(Game(FirstCandidateChooser())))


# The admin configuration of the tests, whatever the environment of the container says
ADMIN_CREDENTIALS = {"username": "admin", "password": "admin"}


@pytest.fixture
def client(game_service: GameService, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An HTTP client (with its own cookies) for an app that uses `game_service`."""
    monkeypatch.setenv("ADMIN_USERNAME", ADMIN_CREDENTIALS["username"])
    monkeypatch.setenv("ADMIN_PASSWORD", ADMIN_CREDENTIALS["password"])
    monkeypatch.setenv("ADMIN_SALT", "test-salt")
    admin_settings = admin_settings_from_env()
    app.dependency_overrides[get_game_service] = lambda: game_service
    app.dependency_overrides[get_admin_settings] = lambda: admin_settings
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def admin_client(client: TestClient) -> TestClient:
    """The same client, after a successful admin login: it carries the admin cookie."""
    response = client.post("/admin/login", json=ADMIN_CREDENTIALS)
    assert response.status_code == 204
    return client
