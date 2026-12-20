"""Tests for the participant endpoints and their cookie (http-api, participant-session)."""

from fastapi.testclient import TestClient

from app.services.game_service import GameService


def is_participant_cookie(set_cookie: str) -> bool:
    """True for a participant cookie that JavaScript cannot read, sent only by the same site."""
    cookie = set_cookie.lower()
    return cookie.startswith("participant_code=") and "httponly" in cookie and "samesite=lax" in cookie


# --- Registration (UC1) -------------------------------------------------------------


def test_registration_returns_id_name_and_code_when_registration_is_open(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)

    response = client.post("/participants", json={"name": "Anna"})

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Anna"
    assert body["id"]
    assert body["code"]


def test_registration_sets_the_participant_cookie_when_it_succeeds(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)

    response = client.post("/participants", json={"name": "Anna"})

    assert is_participant_cookie(response.headers["set-cookie"])
    assert client.cookies["participant_code"] == response.json()["code"]


def test_registration_is_refused_without_cookie_when_registration_is_closed(
    client: TestClient, game_service: GameService
):
    response = client.post("/participants", json={"name": "Anna"})

    assert response.status_code == 409
    assert "set-cookie" not in response.headers
    assert game_service.admin_view().participants == ()


def test_registration_is_refused_when_the_name_is_already_in_use(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    game_service.register("Anna")

    response = client.post("/participants", json={"name": "Anna"})

    assert response.status_code == 409


# --- Login with the personal code (UC8) ---------------------------------------------


def test_login_returns_id_and_name_when_the_code_is_valid(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    anna = game_service.register("Anna")

    response = client.post("/session", json={"code": anna.code})

    assert response.status_code == 200
    assert response.json() == {"id": anna.id, "name": "Anna"}


def test_login_sets_the_participant_cookie_when_the_code_is_valid(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    anna = game_service.register("Anna")

    response = client.post("/session", json={"code": anna.code})

    assert is_participant_cookie(response.headers["set-cookie"])
    assert client.cookies["participant_code"] == anna.code


def test_login_is_refused_without_cookie_when_the_code_is_unknown(client: TestClient):
    response = client.post("/session", json={"code": "unknown-code"})

    assert response.status_code == 404
    assert response.json()["error_code"] == "participant_not_found"
    assert "set-cookie" not in response.headers


def test_login_is_refused_when_the_participant_was_removed(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    anna = game_service.register("Anna")
    game_service.remove(anna.id)

    response = client.post("/session", json={"code": anna.code})

    assert response.status_code == 404
