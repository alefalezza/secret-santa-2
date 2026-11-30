"""The assignment entity: the result of a draw."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Assignment:
    """`giver` gives a present to `receiver`. Immutable: a draw is cancelled, never edited."""

    giver_id: str
    receiver_id: str
