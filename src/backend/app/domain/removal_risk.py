"""Risks shown to the admin before removing a participant (RF1)."""

from enum import Enum

# Minimum number of participants to play while avoiding mutual exchanges (RB8)
MIN_PARTICIPANTS = 3


class RemovalRisk(Enum):
    """A consequence of a removal that the admin should know before confirming it."""

    # The participant was drawn by someone, who will have to draw again
    DRAWN_BY_OTHER = "drawn_by_other"
    # Fewer than MIN_PARTICIPANTS participants would remain
    BELOW_MINIMUM = "below_minimum"
    # The last giver would be left with only themselves to draw
    NOT_COMPLETABLE = "not_completable"
