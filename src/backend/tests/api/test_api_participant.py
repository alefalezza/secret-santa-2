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


# --- Own recipient and draw (UC3, UC2) ----------------------------------------------


def register_all(game_service: GameService, *names: str) -> dict[str, str]:
    """Open registration and register the given names; returns name -> personal code."""
    game_service.set_registration_open(True)
    return {name: game_service.register(name).code for name in names}


def test_me_shows_the_receiver_when_the_participant_has_drawn(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna", "Luca", "Marta")
    game_service.set_draw_open(True)
    game_service.draw(codes["Anna"])  # first valid candidate: Luca
    client.cookies.set("participant_code", codes["Anna"])

    response = client.get("/me")

    assert response.status_code == 200
    assert response.json()["name"] == "Anna"
    assert response.json()["receiver"]["name"] == "Luca"


def test_me_has_no_receiver_when_the_participant_has_not_drawn(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna")
    client.cookies.set("participant_code", codes["Anna"])

    response = client.get("/me")

    assert response.status_code == 200
    assert response.json()["receiver"] is None


def test_draw_returns_someone_else_when_the_draw_is_open(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna", "Luca", "Marta")
    game_service.set_draw_open(True)
    client.cookies.set("participant_code", codes["Anna"])

    response = client.post("/me/draw")

    assert response.status_code == 200
    assert response.json()["name"] in ("Luca", "Marta")


def test_draw_is_refused_with_draw_closed_when_the_draw_is_closed(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna", "Luca", "Marta")
    client.cookies.set("participant_code", codes["Anna"])

    response = client.post("/me/draw")

    assert response.status_code == 409
    assert response.json()["error_code"] == "draw_closed"


def test_draw_is_refused_and_receiver_unchanged_when_the_participant_has_already_drawn(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna", "Luca", "Marta")
    game_service.set_draw_open(True)
    client.cookies.set("participant_code", codes["Anna"])
    first = client.post("/me/draw").json()

    response = client.post("/me/draw")

    assert response.status_code == 409
    assert response.json()["error_code"] == "already_drew"
    assert client.get("/me").json()["receiver"] == first


def test_draw_is_refused_with_no_recipient_available_when_the_participant_is_alone(
    client: TestClient, game_service: GameService
):
    codes = register_all(game_service, "Anna")
    game_service.set_draw_open(True)
    client.cookies.set("participant_code", codes["Anna"])

    response = client.post("/me/draw")

    assert response.status_code == 409
    assert response.json()["error_code"] == "no_recipient_available"


def test_two_409_have_different_error_codes_when_their_causes_differ(admin_client: TestClient):
    admin_client.put("/admin/registration", json={"open": True})
    admin_client.post("/participants", json={"name": "Anna"})

    duplicate = admin_client.post("/participants", json={"name": "Anna"})
    admin_client.put("/admin/registration", json={"open": False})
    closed = admin_client.post("/participants", json={"name": "Luca"})

    assert (duplicate.status_code, duplicate.json()["error_code"]) == (409, "duplicate_name")
    assert (closed.status_code, closed.json()["error_code"]) == (409, "registration_closed")


# --- Recognition from the cookie (participant-session) ------------------------------


def test_draw_is_done_for_the_new_participant_when_called_right_after_registration(
    client: TestClient, game_service: GameService
):
    register_all(game_service, "Luca", "Marta")
    game_service.set_draw_open(True)
    client.post("/participants", json={"name": "Anna"})

    client.post("/me/draw")

    assert client.get("/me").json()["name"] == "Anna"
    assert client.get("/me").json()["receiver"] is not None


def test_requests_are_recognized_when_another_browser_logged_in_with_the_code(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    client.post("/participants", json={"name": "Anna"})
    code = client.cookies["participant_code"]
    other_browser = TestClient(client.app)

    other_browser.post("/session", json={"code": code})

    assert other_browser.get("/me").json()["name"] == "Anna"


def test_me_is_refused_with_not_authenticated_when_there_is_no_participant_cookie(
    client: TestClient,
):
    response = client.get("/me")

    assert response.status_code == 401
    assert response.json()["error_code"] == "not_authenticated"


def test_draw_is_refused_when_there_is_no_participant_cookie(client: TestClient):
    response = client.post("/me/draw")

    assert response.status_code == 401


def test_me_is_refused_when_the_participant_of_the_cookie_was_removed(
    client: TestClient, game_service: GameService
):
    game_service.set_registration_open(True)
    client.post("/participants", json={"name": "Anna"})
    game_service.remove(client.get("/me").json()["id"])

    response = client.get("/me")

    assert response.status_code == 404


def test_draw_is_refused_when_the_admin_has_no_participant_cookie(
    admin_client: TestClient, game_service: GameService
):
    register_all(game_service, "Anna", "Luca", "Marta")
    game_service.set_draw_open(True)

    response = admin_client.post("/me/draw")

    assert response.status_code == 401
