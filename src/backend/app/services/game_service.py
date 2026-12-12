"""The use cases of the game: load the game, call the domain, save."""

import threading
from dataclasses import dataclass

from app.domain.assignment import Assignment
from app.domain.participant import Participant
from app.domain.removal_risk import RemovalRisk
from app.repositories.game_repository import GameRepository


@dataclass(frozen=True)
class GameState:
    """The public state of the game: which phases are open (UC4, UC5)."""

    registration_open: bool
    draw_open: bool


@dataclass(frozen=True)
class AdminView:
    """What the admin sees: participants and draws (UC7)."""

    participants: tuple[Participant, ...]
    assignments: tuple[Assignment, ...]


class GameService:
    """One method per use case. No business rules here: they all live in `Game`.

    Build only one service per application: the lock that serializes the operations
    belongs to the instance, so two services would not protect each other.
    """

    def __init__(self, repository: GameRepository) -> None:
        self._repository = repository
        # One lock for every operation, reads included (doc/dominio.md §4, "Concorrenza")
        self._lock = threading.Lock()

    # --- Phases (UC4, UC5) -------------------------------------------------------

    def state(self) -> GameState:
        with self._lock:
            game = self._repository.get()
            return GameState(game.registration_open, game.draw_open)

    def set_registration_open(self, is_open: bool) -> None:
        with self._lock:
            game = self._repository.get()
            game.set_registration_open(is_open)
            self._repository.save(game)

    def set_draw_open(self, is_open: bool) -> None:
        with self._lock:
            game = self._repository.get()
            game.set_draw_open(is_open)
            self._repository.save(game)

    # --- Participant (UC1, UC8, UC2, UC3) -------------------------------------------

    def register(self, name: str) -> Participant:
        with self._lock:
            game = self._repository.get()
            participant = game.register(name)
            self._repository.save(game)
            return participant

    def login(self, code: str) -> Participant:
        with self._lock:
            return self._repository.get().participant_by_code(code)

    def draw(self, code: str) -> Participant:
        with self._lock:
            game = self._repository.get()
            giver = game.participant_by_code(code)
            receiver = game.draw(giver.id)
            self._repository.save(game)
            return receiver

    def my_receiver(self, code: str) -> Participant | None:
        with self._lock:
            game = self._repository.get()
            participant = game.participant_by_code(code)
            return game.receiver_of(participant.id)

    # --- Admin (UC7, UC6) ----------------------------------------------------------

    def admin_view(self) -> AdminView:
        with self._lock:
            game = self._repository.get()
            return AdminView(game.participants, game.assignments)

    def removal_risks(self, participant_id: str) -> list[RemovalRisk]:
        with self._lock:
            return self._repository.get().removal_risks(participant_id)

    def remove(self, participant_id: str) -> None:
        with self._lock:
            game = self._repository.get()
            game.remove(participant_id)
            self._repository.save(game)
