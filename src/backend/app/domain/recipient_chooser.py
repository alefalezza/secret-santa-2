"""Strategy pattern: how a recipient is chosen among the candidates that the rules allow."""

import random
from collections.abc import Sequence
from typing import Protocol

from app.domain.participant import Participant


class RecipientChooser(Protocol):
    """Picks one recipient. Receives only valid candidates, so it cannot break any rule."""

    def choose(self, candidates: Sequence[Participant]) -> Participant: ...


class RandomRecipientChooser:
    """Picks a candidate at random; pass a seeded `random.Random` for repeatable tests."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()

    def choose(self, candidates: Sequence[Participant]) -> Participant:
        return self._rng.choice(candidates)
