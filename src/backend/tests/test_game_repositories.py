"""Tests for the storage of the only game (game-storage).

The same tests run on both repositories: the in-memory adapter and the test double
used by the service tests. If the double broke the contract, the service tests would prove nothing.
"""

import pytest

from app.adapters.in_memory_game_repository import InMemoryGameRepository
from app.domain.game import Game
from app.repositories.game_repository import GameRepository
from app.services.game_service import GameService
from tests.choosers import FirstCandidateChooser
from tests.repositories import FakeGameRepository


@pytest.fixture(params=["in_memory", "fake"])
def repository(request) -> GameRepository:
    if request.param == "in_memory":
        return InMemoryGameRepository()
    return FakeGameRepository()


def test_game_is_new_and_closed_when_read_for_the_first_time(repository: GameRepository):
    game = repository.get()

    assert game.participants == ()
    assert game.assignments == ()
    assert not game.registration_open
    assert not game.draw_open


def test_saved_game_is_read_back_when_read_again(repository: GameRepository):
    # A new game, not the one returned by get(): otherwise the in-memory test would pass
    # even if save() did nothing, because get() returns the object it keeps
    game = Game()
    game.set_registration_open(True)
    game.register("Anna")

    repository.save(game)

    read = repository.get()
    assert read.registration_open
    assert [p.name for p in read.participants] == ["Anna"]


def test_same_game_object_is_returned_when_in_memory_repository_is_read_twice():
    repository = InMemoryGameRepository()

    assert repository.get() is repository.get()


# --- Replaceable storage: the same use cases with either repository ---------------


def test_register_and_draw_work_when_any_repository_is_used(repository: GameRepository):
    service = GameService(repository)
    service.set_registration_open(True)
    anna = service.register("Anna")
    service.register("Luca")
    service.register("Marta")
    service.set_draw_open(True)

    receiver = service.draw(anna.code)

    # The in-memory adapter uses the random chooser: any valid recipient will do
    assert receiver.name in {"Luca", "Marta"}
    assert service.my_receiver(anna.code) == receiver
