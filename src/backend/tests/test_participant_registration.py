"""Tests for participant registration: open phase, unique name, personal code, lookup by code."""

import pytest

from app.domain.errors import (
    DuplicateNameError,
    ParticipantNotFoundError,
    RegistrationClosedError,
)
from app.domain.game import Game


@pytest.fixture
def open_game() -> Game:
    game = Game()
    game.set_registration_open(True)
    return game


def names(game: Game) -> list[str]:
    return [p.name for p in game.participants]


def test_registration_is_rejected_when_registration_is_closed():
    game = Game()

    with pytest.raises(RegistrationClosedError):
        game.register("Anna")

    assert game.participants == ()


def test_participant_is_listed_when_registration_is_open(open_game: Game):
    open_game.register("Anna")

    assert names(open_game) == ["Anna"]


def test_all_participants_are_listed_when_several_register(open_game: Game):
    open_game.register("Anna")
    open_game.register("Luca")

    assert names(open_game) == ["Anna", "Luca"]


def test_registration_is_rejected_when_name_is_already_used(open_game: Game):
    open_game.register("Anna")

    with pytest.raises(DuplicateNameError):
        open_game.register("Anna")

    assert names(open_game) == ["Anna"]


def test_personal_code_is_not_empty_when_participant_registers(open_game: Game):
    anna = open_game.register("Anna")

    assert anna.code != ""


def test_personal_codes_differ_when_two_participants_register(open_game: Game):
    anna = open_game.register("Anna")
    luca = open_game.register("Luca")

    assert anna.code != luca.code


# --- Lookup by personal code (UC8, RF1) -------------------------------------------


def test_participant_is_found_when_code_belongs_to_them(open_game: Game):
    open_game.register("Anna")
    luca = open_game.register("Luca")

    assert open_game.participant_by_code(luca.code) == luca


def test_lookup_is_rejected_when_code_is_unknown(open_game: Game):
    open_game.register("Anna")

    with pytest.raises(ParticipantNotFoundError):
        open_game.participant_by_code("never-assigned")


def test_lookup_is_rejected_when_participant_was_removed(open_game: Game):
    open_game.register("Anna")
    luca = open_game.register("Luca")
    open_game.remove(luca.id)

    with pytest.raises(ParticipantNotFoundError):
        open_game.participant_by_code(luca.code)


@pytest.mark.parametrize("length", [0, 10], ids=["empty code", "truncated code"])
def test_lookup_is_rejected_when_code_is_only_the_start_of_a_real_code(
    open_game: Game, length: int
):
    # Regression: a partial code must not log anyone in, least of all an empty one
    anna = open_game.register("Anna")

    with pytest.raises(ParticipantNotFoundError):
        open_game.participant_by_code(anna.code[:length])
