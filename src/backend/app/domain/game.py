"""The game aggregate: phases and registration."""

import secrets
import uuid

from app.domain.errors import DuplicateNameError, RegistrationClosedError
from app.domain.participant import Participant


class Game:
    """Aggregate root: the only entry point to change the game phases and the participants."""

    def __init__(self) -> None:
        # Two independent switches (RB6): all four combinations are allowed
        self._registration_open = False
        self._draw_open = False
        self._participants: list[Participant] = []

    @property
    def registration_open(self) -> bool:
        return self._registration_open

    @property
    def draw_open(self) -> bool:
        return self._draw_open

    @property
    def participants(self) -> tuple[Participant, ...]:
        # A tuple, so callers cannot add or remove participants bypassing the rules
        return tuple(self._participants)

    def set_registration_open(self, is_open: bool) -> None:
        """Open or close registration (UC4); the draw phase is not affected."""
        self._registration_open = is_open

    def set_draw_open(self, is_open: bool) -> None:
        """Open or close the draw (UC5); the registration phase is not affected."""
        self._draw_open = is_open

    def register(self, name: str) -> Participant:
        """Register a new participant (UC1) and return it with its personal code."""
        if not self._registration_open:
            raise RegistrationClosedError("Registration is closed")
        if any(p.name == name for p in self._participants):
            raise DuplicateNameError(f"The name '{name}' is already in use")

        # Collisions are not checked: with uuid4 and token_urlsafe they are negligible
        participant = Participant(
            id=str(uuid.uuid4()),
            name=name,
            code=secrets.token_urlsafe(),
        )
        self._participants.append(participant)
        return participant
