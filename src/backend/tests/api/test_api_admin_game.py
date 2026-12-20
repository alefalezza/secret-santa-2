"""Tests for the phases and the admin view over HTTP (http-api: UC4, UC5, UC7)."""

from fastapi.testclient import TestClient

from app.services.game_service import GameService


def test_game_has_registration_open_when_the_admin_opened_it(admin_client: TestClient):
    admin_client.put("/admin/registration", json={"open": True})

    response = admin_client.get("/game")

    assert response.status_code == 200
    assert response.json() == {"registration_open": True, "draw_open": False}


def test_opening_registration_leaves_draw_unchanged_when_the_admin_opens_it(
    admin_client: TestClient,
):
    response = admin_client.put("/admin/registration", json={"open": True})

    assert response.status_code == 200
    assert response.json() == {"registration_open": True, "draw_open": False}


def test_closing_draw_leaves_registration_unchanged_when_the_draw_was_open(
    admin_client: TestClient,
):
    admin_client.put("/admin/draw", json={"open": True})

    response = admin_client.put("/admin/draw", json={"open": False})

    assert response.status_code == 200
    assert response.json() == {"registration_open": False, "draw_open": False}


def test_registration_is_unchanged_when_the_admin_cookie_is_forged(client: TestClient):
    client.cookies.set("admin_session", "forged-value")

    response = client.put("/admin/registration", json={"open": True})

    assert response.status_code == 401
    assert client.get("/game").json()["registration_open"] is False


def test_admin_view_lists_participants_and_draws_when_someone_has_drawn(
    admin_client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    anna = game_service.register("Anna")
    luca = game_service.register("Luca")
    marta = game_service.register("Marta")
    game_service.set_draw_open(True)
    game_service.draw(anna.code)  # first valid candidate: Luca

    response = admin_client.get("/admin/game")

    assert response.status_code == 200
    assert response.json() == {
        "registration_open": True,
        "draw_open": True,
        "participants": [
            {"id": anna.id, "name": "Anna"},
            {"id": luca.id, "name": "Luca"},
            {"id": marta.id, "name": "Marta"},
        ],
        "assignments": [{"giver_id": anna.id, "receiver_id": luca.id}],
    }


def test_admin_view_does_not_contain_personal_codes_when_participants_are_registered(
    admin_client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    anna = game_service.register("Anna")

    response = admin_client.get("/admin/game")

    assert anna.code not in response.text
