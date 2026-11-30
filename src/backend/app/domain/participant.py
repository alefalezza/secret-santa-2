"""The participant entity."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Participant:
    """A registered player. Immutable: no rule needs to change it after registration."""

    id: str
    name: str
    # Personal code shown once at registration; lets the participant log in again (UC8)
    code: str
