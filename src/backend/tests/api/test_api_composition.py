"""Tests for the composition of the API: each test must start from a new game."""

import pytest
from fastapi.testclient import TestClient

from app.api.composition import get_game_service
from app.main import app
from app.services.game_service import GameState


# Run twice in a row: if the game were shared, the second run would find registration open
@pytest.mark.parametrize("run", [1, 2])
def test_game_is_new_when_a_previous_test_changed_it(client: TestClient, run: int):
    service = app.dependency_overrides[get_game_service]()

    assert service.state() == GameState(registration_open=False, draw_open=False)
    service.set_registration_open(True)
