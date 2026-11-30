"""Tests for drawing a recipient: preconditions, RB1-RB4, RB8 and consultation."""

import random

import pytest

from app.domain.errors import (
    AlreadyDrewError,
    DrawClosedError,
    NoRecipientAvailableError,
    ParticipantNotFoundError,
)
from app.domain.game import Game
from app.domain.recipient_chooser import RandomRecipientChooser

# --- Preconditions (UC2, RB3) ----------------------------------------------


def test_participant_gets_another_participant_when_draw_is_open(make_game):
    game, p = make_game("Anna", "Luca", "Marta")

    receiver = game.draw(p["Anna"].id)

    assert receiver.name in {"Luca", "Marta"}


def test_draw_is_rejected_when_draw_is_closed(make_game):
    game, p = make_game("Anna", "Luca", "Marta", draw_open=False)

    with pytest.raises(DrawClosedError):
        game.draw(p["Anna"].id)

    assert game.assignments == ()


def test_draw_is_rejected_when_participant_is_unknown(make_game):
    game, _ = make_game("Anna", "Luca", "Marta")

    with pytest.raises(ParticipantNotFoundError):
        game.draw("not-a-participant")


def test_second_draw_is_rejected_when_participant_already_drew(make_game):
    game, p = make_game("Anna", "Luca", "Marta")
    first = game.draw(p["Anna"].id)

    with pytest.raises(AlreadyDrewError):
        game.draw(p["Anna"].id)

    assert game.receiver_of(p["Anna"].id) == first


# --- RB1, RB2 ----------------------------------------------------------------


def test_receiver_is_the_other_participant_when_only_two_are_registered(make_game):
    game, p = make_game("Anna", "Luca")

    assert game.draw(p["Anna"].id).name == "Luca"


def test_receiver_is_neither_self_nor_already_drawn_when_someone_drew_before(make_game):
    game, p = make_game("Anna", "Luca", "Marta")
    assert game.draw(p["Anna"].id).name == "Luca"

    receiver = game.draw(p["Marta"].id)

    assert receiver.name not in {"Luca", "Marta"}


# --- RB4: rule of the last one -------------------------------------------------


def test_candidate_leaving_a_dead_end_is_discarded_when_three_participants_play(make_game):
    game, p = make_game("Anna", "Luca", "Marta")
    assert game.draw(p["Anna"].id).name == "Luca"

    # Drawing Anna would leave Marta able to draw only herself
    assert game.draw(p["Luca"].id).name == "Marta"


def test_draw_is_rejected_when_only_one_participant_is_registered(make_game):
    game, p = make_game("Anna")

    with pytest.raises(NoRecipientAvailableError):
        game.draw(p["Anna"].id)

    assert game.assignments == ()


# --- RB8: no mutual exchange, if avoidable -------------------------------------


def test_direct_exchange_is_discarded_when_other_candidates_exist(make_game):
    game, p = make_game("Anna", "Luca", "Marta", "Paolo")
    assert game.draw(p["Anna"].id).name == "Luca"

    # The first candidate for Luca would be Anna: a mutual exchange
    assert game.draw(p["Luca"].id).name != "Anna"


def test_closing_the_loop_is_discarded_when_it_forces_an_exchange(make_game):
    game, p = make_game("Anna", "Luca", "Marta", "Paolo", "Sara")
    assert game.draw(p["Anna"].id).name == "Luca"
    assert game.draw(p["Luca"].id).name == "Marta"

    # Marta -> Anna would leave Paolo and Sara able only to draw each other
    assert game.draw(p["Marta"].id).name != "Anna"


def test_exchange_is_allowed_when_only_two_participants_play(make_game):
    game, p = make_game("Anna", "Luca")
    game.draw(p["Anna"].id)

    assert game.draw(p["Luca"].id).name == "Anna"


# --- Complete games (RB1-RB4, RB8, I1-I3) ---------------------------------------

NAMES = ["Anna", "Luca", "Marta", "Paolo", "Sara"]


@pytest.mark.parametrize("n", [2, 3, 5])
@pytest.mark.parametrize("seed", range(30))
def test_game_completes_with_valid_assignments_when_everyone_draws(n: int, seed: int):
    rng = random.Random(seed)
    game = Game(RandomRecipientChooser(rng))
    game.set_registration_open(True)
    people = [game.register(name) for name in NAMES[:n]]
    game.set_draw_open(True)

    # Different drawing order for each seed
    for giver in rng.sample(people, k=n):
        game.draw(giver.id)

    pairs = {(a.giver_id, a.receiver_id) for a in game.assignments}
    ids = {p.id for p in people}
    assert {g for g, _ in pairs} == ids  # everyone drew exactly once (I3, RB4)
    assert {r for _, r in pairs} == ids  # everyone was drawn exactly once (I2, RB4)
    assert len(game.assignments) == n
    assert all(g != r for g, r in pairs)  # I1
    if n >= 3:
        assert not any((r, g) in pairs for g, r in pairs)  # RB8


# --- Consultation (UC3, UC7) ------------------------------------------------------


def test_receiver_is_returned_when_participant_has_drawn(make_game):
    game, p = make_game("Anna", "Luca", "Marta")
    game.draw(p["Anna"].id)

    assert game.receiver_of(p["Anna"].id) == p["Luca"]


def test_no_receiver_is_returned_when_participant_has_not_drawn(make_game):
    game, p = make_game("Anna", "Luca", "Marta")

    assert game.receiver_of(p["Anna"].id) is None


def test_all_draws_are_listed_when_two_participants_have_drawn(make_game):
    game, p = make_game("Anna", "Luca", "Marta")
    game.draw(p["Anna"].id)
    game.draw(p["Luca"].id)

    pairs = {(a.giver_id, a.receiver_id) for a in game.assignments}
    assert pairs == {(p["Anna"].id, p["Luca"].id), (p["Luca"].id, p["Marta"].id)}
