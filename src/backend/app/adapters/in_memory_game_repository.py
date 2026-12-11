"""In-memory storage of the game: lost when the process stops."""

from app.domain.game import Game


class InMemoryGameRepository:
    """Implements `GameRepository` by keeping a reference to the game."""

    def __init__(self) -> None:
        self._game = Game()

    def get(self) -> Game:
        # The same object, not a copy (doc/dominio.md §4): the service lock serializes its use
        return self._game

    def save(self, game: Game) -> None:
        self._game = game
