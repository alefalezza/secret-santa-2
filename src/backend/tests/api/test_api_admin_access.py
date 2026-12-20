"""Tests for the admin login and the protection of the admin endpoints (admin-access)."""

import pytest
from fastapi.testclient import TestClient

from app.api.composition import admin_settings_from_env, get_admin_settings
from app.main import app



def test_login_sets_http_only_lax_admin_cookie_when_credentials_are_right(client: TestClient):
    response = client.post("/admin/login", json={"username": "admin", "password": "admin"})

    assert response.status_code == 204
    cookie = response.headers["set-cookie"].lower()
    assert cookie.startswith("admin_session=")
    assert "httponly" in cookie
    assert "samesite=lax" in cookie


@pytest.mark.parametrize(
    "credentials",
    [
        {"username": "admin", "password": "wrong"},
        {"username": "wrong", "password": "admin"},
    ],
    ids=["wrong password", "wrong username"],
)
def test_login_is_refused_without_cookie_when_credentials_are_wrong(
    client: TestClient, credentials: dict[str, str]
):
    response = client.post("/admin/login", json=credentials)

    assert response.status_code == 401
    assert response.json()["error_code"] == "invalid_credentials"
    assert "set-cookie" not in response.headers


def test_admin_game_is_refused_when_there_is_no_admin_cookie(client: TestClient):
    response = client.get("/admin/game")

    assert response.status_code == 401
    assert response.json()["error_code"] == "not_authenticated"


def test_admin_game_is_refused_when_the_admin_cookie_is_forged(client: TestClient):
    client.cookies.set("admin_session", "forged-value")

    response = client.get("/admin/game")

    assert response.status_code == 401
    assert response.json()["error_code"] == "not_authenticated"


def test_admin_game_is_allowed_when_the_admin_has_logged_in(admin_client: TestClient):
    response = admin_client.get("/admin/game")

    assert response.status_code == 200


def test_admin_cookie_is_still_valid_when_the_app_restarts_with_the_same_configuration(
    admin_client: TestClient,
):
    # A restart rebuilds the admin settings from the same environment
    app.dependency_overrides[get_admin_settings] = admin_settings_from_env

    response = admin_client.get("/admin/game")

    assert response.status_code == 200


def test_admin_cookie_is_no_longer_valid_when_the_app_restarts_with_another_salt(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("ADMIN_SALT", "another-salt")
    app.dependency_overrides[get_admin_settings] = admin_settings_from_env

    response = admin_client.get("/admin/game")

    assert response.status_code == 401
