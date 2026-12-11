"""The port through which the service loads and stores the game."""

from typing import Protocol

from app.domain.game import Game


class GameRepository(Protocol):
    """Keeps the only game (doc/dominio.md §4). Adapters implement it without inheriting from it."""

    def get(self) -> Game:
        """The game saved last, or a new closed game if nothing was saved yet."""
        ...

    def save(self, game: Game) -> None:
        """Store the game, so the next `get()` sees its changes."""
        ...
