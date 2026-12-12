"""Tests for the game phases: registration and draw, two independent switches."""

import pytest

from app.domain.game import Game


def test_both_phases_are_closed_when_game_is_created():
    game = Game()

    assert game.registration_open is False
    assert game.draw_open is False


def test_registration_opens_when_draw_is_closed():
    game = Game()

    game.set_registration_open(True)

    assert game.registration_open is True
    assert game.draw_open is False


def test_registration_closes_without_changing_draw_when_both_are_open():
    game = Game()
    game.set_registration_open(True)
    game.set_draw_open(True)

    game.set_registration_open(False)

    assert game.registration_open is False
    assert game.draw_open is True


def test_draw_opens_when_registration_is_closed():
    game = Game()

    game.set_draw_open(True)

    assert game.draw_open is True
    assert game.registration_open is False


def test_draw_closes_without_changing_registration_when_both_are_open():
    game = Game()
    game.set_registration_open(True)
    game.set_draw_open(True)

    game.set_draw_open(False)

    assert game.draw_open is False
    assert game.registration_open is True


def test_registration_stays_open_when_opened_twice():
    game = Game()
    game.set_registration_open(True)

    game.set_registration_open(True)

    assert game.registration_open is True


def test_draw_stays_closed_when_closed_twice():
    # Start from an open draw: starting from a new game, the test would also pass
    # if set_draw_open flipped the phase instead of setting it
    game = Game()
    game.set_draw_open(True)
    game.set_draw_open(False)

    game.set_draw_open(False)

    assert game.draw_open is False


@pytest.mark.parametrize("registration_open", [False, True])
@pytest.mark.parametrize("draw_open", [False, True])
def test_any_combination_of_phases_is_allowed_when_set_independently(
    registration_open: bool, draw_open: bool
):
    game = Game()

    game.set_registration_open(registration_open)
    game.set_draw_open(draw_open)

    assert game.registration_open is registration_open
    assert game.draw_open is draw_open
