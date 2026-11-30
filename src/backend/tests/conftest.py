"""Shared test helpers."""

from collections.abc import Callable

import pytest

from app.domain.game import Game
from app.domain.participant import Participant
from app.domain.recipient_chooser import RecipientChooser
from tests.choosers import FirstCandidateChooser

GameFactory = Callable[..., tuple[Game, dict[str, Participant]]]


@pytest.fixture
def make_game() -> GameFactory:
    """Build a game with the given participants, registration and draw open.

    Returns the game and a dict from name to participant, so tests can speak in names.
    """

    def factory(
        *names: str, chooser: RecipientChooser | None = None, draw_open: bool = True
    ) -> tuple[Game, dict[str, Participant]]:
        game = Game(chooser or FirstCandidateChooser())
        game.set_registration_open(True)
        people = {name: game.register(name) for name in names}
        game.set_draw_open(draw_open)
        return game, people

    return factory
