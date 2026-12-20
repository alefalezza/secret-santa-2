"""Tests for the public endpoints of the game: health check and state (http-api)."""

from fastapi.testclient import TestClient


def test_health_returns_ok_when_the_application_is_up(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_game_has_both_phases_closed_when_just_started(client: TestClient):
    response = client.get("/game")

    assert response.status_code == 200
    assert response.json() == {"registration_open": False, "draw_open": False}
