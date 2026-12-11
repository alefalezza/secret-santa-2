"""Simultaneous draws must not break I2 and I3 (requisiti §7, doc/dominio.md §4)."""

import threading

from app.services.game_service import GameService
from tests.repositories import FakeGameRepository

PARTICIPANTS = 20


def test_invariants_hold_when_everyone_draws_at_the_same_time():
    # A slow get() widens the gap between loading and saving: without the lock,
    # threads would draw on the same old copy and overwrite each other's draws
    service = GameService(FakeGameRepository(delay=0.01))
    service.set_registration_open(True)
    codes = [service.register(f"Player {i}").code for i in range(PARTICIPANTS)]
    service.set_draw_open(True)

    start = threading.Barrier(PARTICIPANTS)
    # An exception in a thread does not fail the test by itself: collect it
    errors: list[Exception] = []

    def draw(code: str) -> None:
        start.wait()  # all threads start together
        try:
            service.draw(code)
        except Exception as error:
            errors.append(error)

    threads = [threading.Thread(target=draw, args=(code,)) for code in codes]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    assignments = service.admin_view().assignments
    givers = [a.giver_id for a in assignments]
    receivers = [a.receiver_id for a in assignments]
    # I2: everyone has exactly one recipient
    assert len(givers) == PARTICIPANTS
    assert len(set(givers)) == PARTICIPANTS
    # I3: nobody is drawn twice
    assert len(set(receivers)) == PARTICIPANTS
