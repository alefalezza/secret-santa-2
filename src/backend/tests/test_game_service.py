"""Tests for the use cases run through `GameService` (UC1-UC8, RF1)."""

import pytest

from app.domain.errors import DrawClosedError, DuplicateNameError, ParticipantNotFoundError
from app.domain.game import Game
from app.domain.participant import Participant
from app.domain.removal_risk import RemovalRisk
from app.services.game_service import GameService, GameState
from tests.choosers import FirstCandidateChooser
from tests.repositories import FakeGameRepository


@pytest.fixture
def service() -> GameService:
    # The fake repository returns copies, so a change the service forgets to save is lost.
    # Deterministic draws: always the first valid candidate, in registration order
    return GameService(FakeGameRepository(Game(FirstCandidateChooser())))


def register_all(service: GameService, *names: str) -> dict[str, Participant]:
    """Open registration and register the given names; returns name -> participant."""
    service.set_registration_open(True)
    return {name: service.register(name) for name in names}


def admin_names(service: GameService) -> list[str]:
    return [p.name for p in service.admin_view().participants]


# --- Effects persist between operations -----------------------------------------


def test_state_shows_open_phases_when_admin_opens_them(service: GameService):
    assert service.state() == GameState(registration_open=False, draw_open=False)

    service.set_registration_open(True)
    service.set_draw_open(True)

    assert service.state() == GameState(registration_open=True, draw_open=True)


def test_state_tells_the_phases_apart_when_only_registration_is_open(service: GameService):
    # With both phases equal, swapping them in GameState would go unnoticed
    service.set_registration_open(True)

    assert service.state() == GameState(registration_open=True, draw_open=False)


def test_state_shows_draw_closed_when_admin_closes_it(service: GameService):
    service.set_draw_open(True)

    service.set_draw_open(False)

    assert service.state().draw_open is False


def test_participant_is_seen_by_admin_when_they_register(service: GameService):
    register_all(service, "Anna")

    assert admin_names(service) == ["Anna"]


# --- Participant operations by personal code -----------------------------------------


def test_participant_is_recognised_when_logging_in_with_their_code(service: GameService):
    p = register_all(service, "Anna")

    assert service.login(p["Anna"].code) == p["Anna"]


def test_receiver_is_the_drawn_one_when_participant_checks_after_drawing(service: GameService):
    p = register_all(service, "Anna", "Luca", "Marta")
    service.set_draw_open(True)

    drawn = service.draw(p["Anna"].code)

    assert service.my_receiver(p["Anna"].code) == drawn


def test_no_receiver_is_shown_when_participant_has_not_drawn(service: GameService):
    p = register_all(service, "Anna")

    assert service.my_receiver(p["Anna"].code) is None


@pytest.mark.parametrize("operation", ["login", "draw", "my_receiver"])
def test_operation_is_rejected_when_code_is_unknown(service: GameService, operation: str):
    register_all(service, "Anna")
    # Draw open, so a rejected draw can only be due to the code
    service.set_draw_open(True)

    with pytest.raises(ParticipantNotFoundError):
        getattr(service, operation)("unknown")


# --- Admin operations ------------------------------------------------------------------


def test_admin_sees_participants_and_draws_when_someone_has_drawn(service: GameService):
    p = register_all(service, "Anna", "Luca", "Marta")
    service.set_draw_open(True)
    service.draw(p["Anna"].code)

    view = service.admin_view()

    assert [x.name for x in view.participants] == ["Anna", "Luca", "Marta"]
    assert [a.giver_id for a in view.assignments] == [p["Anna"].id]


def test_drawn_participant_is_removed_when_admin_checks_risks_then_removes(service: GameService):
    p = register_all(service, "Anna", "Luca", "Marta", "Paolo")
    service.set_draw_open(True)
    assert service.draw(p["Anna"].code) == p["Luca"]

    risks = service.removal_risks(p["Luca"].id)
    service.remove(p["Luca"].id)

    assert risks == [RemovalRisk.DRAWN_BY_OTHER]
    assert admin_names(service) == ["Anna", "Marta", "Paolo"]
    assert service.my_receiver(p["Anna"].code) is None


def test_login_is_rejected_when_participant_was_removed(service: GameService):
    p = register_all(service, "Anna", "Luca", "Marta")
    service.remove(p["Luca"].id)

    with pytest.raises(ParticipantNotFoundError):
        service.login(p["Luca"].code)


# --- Rejected operations leave no trace ------------------------------------------------


def test_draw_is_rejected_and_nothing_changes_when_draw_is_closed(service: GameService):
    p = register_all(service, "Anna", "Luca", "Marta")

    with pytest.raises(DrawClosedError):
        service.draw(p["Anna"].code)

    assert service.admin_view().assignments == ()


def test_registration_is_rejected_and_nothing_changes_when_name_is_used(service: GameService):
    register_all(service, "Anna")

    with pytest.raises(DuplicateNameError):
        service.register("Anna")

    assert admin_names(service) == ["Anna"]
