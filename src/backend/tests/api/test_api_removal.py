"""Tests for the removal of a participant over HTTP (http-api: UC6, RF1)."""

import pytest
from fastapi.testclient import TestClient

from app.domain.participant import Participant
from app.services.game_service import GameService


@pytest.fixture
def anna_drew_luca(game_service: GameService) -> dict[str, Participant]:
    """Anna, Luca and Marta are registered and Anna has drawn Luca."""
    game_service.set_registration_open(True)
    people = {name: game_service.register(name) for name in ("Anna", "Luca", "Marta")}
    game_service.set_draw_open(True)
    game_service.draw(people["Anna"].code)  # first valid candidate: Luca
    return people


def test_risks_are_listed_and_nothing_changes_when_the_removed_one_was_drawn(
    admin_client: TestClient, anna_drew_luca: dict[str, Participant]
):
    luca = anna_drew_luca["Luca"]

    response = admin_client.get(f"/admin/participants/{luca.id}/removal-risks")

    assert response.status_code == 200
    assert set(response.json()) == {"drawn_by_other", "below_minimum"}
    names = [p["name"] for p in admin_client.get("/admin/game").json()["participants"]]
    assert "Luca" in names


def test_removal_cancels_the_draw_when_the_removed_one_was_drawn(
    admin_client: TestClient, anna_drew_luca: dict[str, Participant]
):
    luca = anna_drew_luca["Luca"]

    response = admin_client.delete(f"/admin/participants/{luca.id}")

    assert response.status_code == 204
    view = admin_client.get("/admin/game").json()
    assert "Luca" not in [p["name"] for p in view["participants"]]
    assert view["assignments"] == []


def test_me_has_no_receiver_when_the_receiver_was_removed(
    admin_client: TestClient, anna_drew_luca: dict[str, Participant]
):
    admin_client.delete(f"/admin/participants/{anna_drew_luca['Luca'].id}")
    anna_browser = TestClient(admin_client.app, cookies={"participant_code": anna_drew_luca["Anna"].code})

    response = anna_browser.get("/me")

    assert response.status_code == 200
    assert response.json()["receiver"] is None


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("DELETE", "/admin/participants/unknown-id"),
        ("GET", "/admin/participants/unknown-id/removal-risks"),
    ],
)
def test_removal_endpoints_answer_404_when_the_participant_does_not_exist(
    admin_client: TestClient, method: str, path: str
):
    response = admin_client.request(method, path)

    assert response.status_code == 404
    assert response.json()["error_code"] == "participant_not_found"
