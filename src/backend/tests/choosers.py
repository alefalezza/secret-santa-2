"""Deterministic recipient strategies for tests."""

from collections.abc import Sequence

from app.domain.participant import Participant


class FirstCandidateChooser:
    """Always the first valid candidate (candidates are in registration order)."""

    def choose(self, candidates: Sequence[Participant]) -> Participant:
        return candidates[0]


class LastCandidateChooser:
    """Always the last valid candidate (candidates are in registration order)."""

    def choose(self, candidates: Sequence[Participant]) -> Participant:
        return candidates[-1]
