"""Tests for the recipient choice strategy and for plugging it into Game."""

import random
from collections.abc import Sequence

from app.domain.game import Game
from app.domain.participant import Participant
from app.domain.recipient_chooser import RandomRecipientChooser

CANDIDATES = [Participant(id=str(i), name=f"P{i}", code=f"c{i}") for i in range(5)]


class RecordingLastChooser:
    """Picks the last candidate and remembers every list of candidates it was offered."""

    def __init__(self) -> None:
        self.offered: list[list[Participant]] = []

    def choose(self, candidates: Sequence[Participant]) -> Participant:
        self.offered.append(list(candidates))
        return candidates[-1]


def test_random_chooser_returns_a_candidate_when_called_many_times():
    chooser = RandomRecipientChooser(random.Random(42))

    for _ in range(100):
        assert chooser.choose(CANDIDATES) in CANDIDATES


def test_random_chooser_repeats_its_choices_when_seed_is_the_same():
    first = RandomRecipientChooser(random.Random(7))
    second = RandomRecipientChooser(random.Random(7))

    assert [first.choose(CANDIDATES) for _ in range(20)] == [
        second.choose(CANDIDATES) for _ in range(20)
    ]


def test_game_works_when_created_without_a_chooser():
    game = Game()
    game.set_registration_open(True)
    anna = game.register("Anna")
    game.register("Luca")
    game.set_draw_open(True)

    assert game.draw(anna.id).name == "Luca"


def test_game_uses_the_custom_chooser_when_everyone_draws(make_game):
    chooser = RecordingLastChooser()
    game, p = make_game("Anna", "Luca", "Marta", "Paolo", "Sara", chooser=chooser)

    receivers = [game.draw(person.id) for person in p.values()]

    # Every draw is the strategy's choice: the last of the candidates it was offered
    assert len(chooser.offered) == 5
    assert all(r == offered[-1] for r, offered in zip(receivers, chooser.offered))
    # ...and the game is still complete and valid (RB1-RB4, RB8)
    pairs = {(a.giver_id, a.receiver_id) for a in game.assignments}
    ids = {person.id for person in p.values()}
    assert {g for g, _ in pairs} == ids
    assert {r for _, r in pairs} == ids
    assert all(g != r for g, r in pairs)
    assert not any((r, g) in pairs for g, r in pairs)
