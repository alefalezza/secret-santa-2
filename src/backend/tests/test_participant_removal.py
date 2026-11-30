"""Tests for removing a participant (UC6, RF1, RB5) and for the removal risks."""

import pytest

from app.domain.errors import NoRecipientAvailableError, ParticipantNotFoundError
from app.domain.removal_risk import RemovalRisk
from tests.choosers import LastCandidateChooser


def names(game) -> set[str]:
    return {p.name for p in game.participants}


def draws(game, p) -> set[tuple[str, str]]:
    """Assignments as (giver name, receiver name) pairs."""
    by_id = {person.id: name for name, person in p.items()}
    return {(by_id[a.giver_id], by_id[a.receiver_id]) for a in game.assignments}


@pytest.fixture
def full_circle(make_game):
    """Anna -> Luca -> Marta -> Anna, draw open."""
    game, p = make_game("Anna", "Luca", "Marta")
    game.draw(p["Anna"].id)
    game.draw(p["Luca"].id)
    game.draw(p["Marta"].id)
    assert draws(game, p) == {("Anna", "Luca"), ("Luca", "Marta"), ("Marta", "Anna")}
    return game, p


@pytest.fixture
def mutual_pair(make_game):
    """Only Anna and Luca, who drew each other (unavoidable with two participants)."""
    game, p = make_game("Anna", "Luca")
    game.draw(p["Anna"].id)
    game.draw(p["Luca"].id)
    return game, p


# --- Removal (UC6, RB5) --------------------------------------------------------


def test_participant_is_removed_when_draw_is_closed(make_game):
    game, p = make_game("Anna", "Luca", "Marta", draw_open=False)

    game.remove(p["Marta"].id)

    assert names(game) == {"Anna", "Luca"}


def test_removal_is_rejected_when_participant_is_unknown(make_game):
    game, _ = make_game("Anna", "Luca", "Marta")

    with pytest.raises(ParticipantNotFoundError):
        game.remove("not-a-participant")

    assert names(game) == {"Anna", "Luca", "Marta"}


def test_removed_participant_is_not_drawn_when_others_draw(make_game):
    # Without the removal, the "last candidate" strategy would pick Paolo for Anna
    game, p = make_game("Anna", "Luca", "Marta", "Paolo", chooser=LastCandidateChooser())
    game.remove(p["Paolo"].id)

    assert game.draw(p["Anna"].id).name == "Marta"


# --- Cancelled draws (RF1) --------------------------------------------------------


def test_receiver_becomes_free_when_the_removed_participant_had_drawn(full_circle):
    game, p = full_circle

    game.remove(p["Anna"].id)

    assert ("Anna", "Luca") not in draws(game, p)
    assert all(a.receiver_id != p["Luca"].id for a in game.assignments)


def test_giver_has_no_receiver_when_the_removed_participant_had_been_drawn(full_circle):
    game, p = full_circle

    game.remove(p["Anna"].id)

    assert ("Marta", "Anna") not in draws(game, p)
    assert game.receiver_of(p["Marta"].id) is None


def test_giver_draws_the_only_free_one_when_drawing_again_after_removal(full_circle):
    game, p = full_circle
    game.remove(p["Anna"].id)

    # Luca already drew Marta: the exchange is unavoidable, so it is allowed (RB4 over RB8)
    assert game.draw(p["Marta"].id).name == "Luca"


# --- Removal always allowed (RF1, Q5) -----------------------------------------------


def test_removal_happens_when_it_makes_the_game_not_completable(mutual_pair):
    game, p = mutual_pair

    game.remove(p["Anna"].id)

    assert names(game) == {"Luca"}
    assert game.assignments == ()
    assert game.receiver_of(p["Luca"].id) is None


def test_blocked_participant_cannot_draw_when_left_alone(mutual_pair):
    game, p = mutual_pair
    game.remove(p["Anna"].id)

    with pytest.raises(NoRecipientAvailableError):
        game.draw(p["Luca"].id)


def test_blocked_participant_can_draw_when_someone_new_registers(mutual_pair):
    game, p = mutual_pair
    game.remove(p["Anna"].id)

    game.register("Paolo")

    assert game.draw(p["Luca"].id).name == "Paolo"


# --- Removal risks (RF1) --------------------------------------------------------------


def test_no_risk_is_reported_when_nobody_has_drawn(make_game):
    game, p = make_game("Anna", "Luca", "Marta", "Paolo")

    assert game.removal_risks(p["Paolo"].id) == []


def test_drawn_by_other_is_reported_when_participant_was_drawn(make_game):
    game, p = make_game("Anna", "Luca", "Marta", "Paolo")
    assert game.draw(p["Anna"].id).name == "Luca"

    assert game.removal_risks(p["Luca"].id) == [RemovalRisk.DRAWN_BY_OTHER]


def test_below_minimum_is_reported_when_fewer_than_three_would_remain(make_game):
    game, p = make_game("Anna", "Luca", "Marta")

    assert game.removal_risks(p["Marta"].id) == [RemovalRisk.BELOW_MINIMUM]


def test_all_risks_are_reported_when_removal_leaves_a_dead_end(mutual_pair):
    game, p = mutual_pair

    assert game.removal_risks(p["Anna"].id) == [
        RemovalRisk.DRAWN_BY_OTHER,
        RemovalRisk.BELOW_MINIMUM,
        RemovalRisk.NOT_COMPLETABLE,
    ]


def test_game_is_unchanged_when_risks_are_requested(mutual_pair):
    game, p = mutual_pair

    game.removal_risks(p["Anna"].id)

    assert names(game) == {"Anna", "Luca"}
    assert draws(game, p) == {("Anna", "Luca"), ("Luca", "Anna")}


def test_risk_request_is_rejected_when_participant_is_unknown(make_game):
    game, _ = make_game("Anna", "Luca", "Marta")

    with pytest.raises(ParticipantNotFoundError):
        game.removal_risks("not-a-participant")
