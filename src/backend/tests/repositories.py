"""A test double for `GameRepository`."""

import copy
import time

from app.domain.game import Game


class FakeGameRepository:
    """Stores a copy of the game, like a real database would.

    Because `get()` returns a copy, a change that the service forgets to save is lost.
    `delay` makes `get()` slow, to widen the gap between loading and saving.
    """

    def __init__(self, game: Game | None = None, delay: float = 0.0) -> None:
        self._game = game or Game()
        self._delay = delay

    def get(self) -> Game:
        game = copy.deepcopy(self._game)
        time.sleep(self._delay)
        return game

    def save(self, game: Game) -> None:
        self._game = copy.deepcopy(game)
