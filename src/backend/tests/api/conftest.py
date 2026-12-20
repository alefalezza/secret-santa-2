"""Fixtures for the API tests: every test gets a new game behind the HTTP endpoints."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.composition import get_game_service
from app.domain.game import Game
from app.main import app
from app.services.game_service import GameService
from tests.choosers import FirstCandidateChooser
from tests.repositories import FakeGameRepository


@pytest.fixture
def game_service() -> GameService:
    # Deterministic draws: always the first valid candidate, in registration order
    return GameService(FakeGameRepository(Game(FirstCandidateChooser())))


@pytest.fixture
def client(game_service: GameService) -> Iterator[TestClient]:
    """An HTTP client (with its own cookies) for an app that uses `game_service`."""
    app.dependency_overrides[get_game_service] = lambda: game_service
    yield TestClient(app)
    app.dependency_overrides.clear()
