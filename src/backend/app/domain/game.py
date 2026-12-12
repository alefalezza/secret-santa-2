"""The game aggregate: phases, registration, draw and removal."""

import secrets
import uuid

from app.domain.assignment import Assignment
from app.domain.errors import (
    AlreadyDrewError,
    DrawClosedError,
    DuplicateNameError,
    NoRecipientAvailableError,
    ParticipantNotFoundError,
    RegistrationClosedError,
)
from app.domain.participant import Participant
from app.domain.recipient_chooser import RandomRecipientChooser, RecipientChooser
from app.domain.removal_risk import MIN_PARTICIPANTS, RemovalRisk


class Game:
    """Aggregate root: the only entry point to change phases, participants and assignments."""

    def __init__(self, chooser: RecipientChooser | None = None) -> None:
        # Two independent switches (RB6): all four combinations are allowed
        self._registration_open = False
        self._draw_open = False
        self._participants: list[Participant] = []
        self._assignments: list[Assignment] = []
        self._chooser = chooser or RandomRecipientChooser()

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

    @property
    def assignments(self) -> tuple[Assignment, ...]:
        """All draws made so far (UC7), read-only."""
        return tuple(self._assignments)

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

    # --- Draw ---------------------------------------------------------------

    def draw(self, giver_id: str) -> Participant:
        """Draw a recipient for a participant (UC2) and return it."""
        if not self._draw_open:
            raise DrawClosedError("The draw is closed")
        giver = self._find(giver_id)
        if self.receiver_of(giver_id) is not None:
            raise AlreadyDrewError(f"'{giver.name}' has already drawn")

        candidates = self._candidates(giver_id)
        if not candidates:
            raise NoRecipientAvailableError(f"No recipient available for '{giver.name}'")

        receiver = self._chooser.choose(candidates)
        # The strategy only picks among valid candidates: anything else is a programming error
        assert receiver in candidates, "The chooser returned a participant that is not a candidate"
        self._assignments.append(Assignment(giver_id=giver_id, receiver_id=receiver.id))
        return receiver

    def receiver_of(self, participant_id: str) -> Participant | None:
        """The recipient drawn by a participant (UC3), or None if they have not drawn yet."""
        for assignment in self._assignments:
            if assignment.giver_id == participant_id:
                return self._find(assignment.receiver_id)
        return None

    def _candidates(self, giver_id: str) -> list[Participant]:
        """Recipients that `giver_id` may draw, in registration order (doc/dominio.md §2)."""
        ids = [p.id for p in self._participants]
        already_drawn = {a.receiver_id for a in self._assignments}

        # RB1, RB2: never yourself, never someone already drawn by another participant
        free = [p for p in self._participants if p.id != giver_id and p.id not in already_drawn]

        # RB4: discard candidates that would leave the last giver able to draw only themselves
        valid = [
            p
            for p in free
            if not self._is_dead_end(ids, self._assignments + [Assignment(giver_id, p.id)])
        ]

        # RB8: prefer candidates that create no mutual exchange, now or later.
        # If there are none, the exchange is unavoidable and RB4 wins.
        without_swap = [p for p in valid if not self._creates_swap(giver_id, p.id)]
        return without_swap or valid

    def _creates_swap(self, giver_id: str, receiver_id: str) -> bool:
        """True if `giver -> receiver` is a mutual exchange or makes one unavoidable."""
        if Assignment(receiver_id, giver_id) in self._assignments:
            return True
        ids = [p.id for p in self._participants]
        return self._has_forced_swap(ids, self._assignments + [Assignment(giver_id, receiver_id)])

    # --- Rules on a game state (used by draw and by removal) -----------------

    @staticmethod
    def _pending_and_free(
        participant_ids: list[str], assignments: list[Assignment]
    ) -> tuple[set[str], set[str]]:
        """Who still has to draw, and who can still be drawn."""
        givers = {a.giver_id for a in assignments}
        receivers = {a.receiver_id for a in assignments}
        pending = {i for i in participant_ids if i not in givers}
        free = {i for i in participant_ids if i not in receivers}
        return pending, free

    @classmethod
    def _is_dead_end(cls, participant_ids: list[str], assignments: list[Assignment]) -> bool:
        """Rule of the last one: a single giver is left and the only free recipient is themselves."""
        pending, free = cls._pending_and_free(participant_ids, assignments)
        return len(pending) == 1 and pending == free

    @classmethod
    def _has_forced_swap(cls, participant_ids: list[str], assignments: list[Assignment]) -> bool:
        """True if the only way to complete the game is a mutual exchange (RB8)."""
        pending, free = cls._pending_and_free(participant_ids, assignments)
        # Two givers left, who are also the only free recipients: they can only draw each other
        if len(pending) == 2 and pending == free:
            return True
        # One giver left, whose only possible recipient has already drawn them
        if len(pending) == 1 and len(free) == 1 and pending != free:
            (giver_id,) = pending
            (receiver_id,) = free
            return Assignment(receiver_id, giver_id) in assignments
        return False

    # --- Removal ------------------------------------------------------------

    def remove(self, participant_id: str) -> None:
        """Remove a participant (UC6) and cancel the draws involving them (RF1). Always allowed."""
        self._participants, self._assignments = self._state_without(participant_id)

    def removal_risks(self, participant_id: str) -> list[RemovalRisk]:
        """Risks of removing a participant (RF1), computed without changing the game."""
        participants, assignments = self._state_without(participant_id)

        risks = []
        if any(a.receiver_id == participant_id for a in self._assignments):
            risks.append(RemovalRisk.DRAWN_BY_OTHER)
        if len(participants) < MIN_PARTICIPANTS:
            risks.append(RemovalRisk.BELOW_MINIMUM)
        if self._is_dead_end([p.id for p in participants], assignments):
            risks.append(RemovalRisk.NOT_COMPLETABLE)
        return risks

    def _state_without(self, participant_id: str) -> tuple[list[Participant], list[Assignment]]:
        """Participants and assignments left after a removal: shared by `remove` and `removal_risks`."""
        self._find(participant_id)
        participants = [p for p in self._participants if p.id != participant_id]
        # Whoever drew the removed participant must draw again; whoever they drew becomes free
        assignments = [
            a for a in self._assignments if participant_id not in (a.giver_id, a.receiver_id)
        ]
        return participants, assignments

    # --- Lookup -------------------------------------------------------------

    def participant_by_code(self, code: str) -> Participant:
        """The participant who owns a personal code (UC8).

        Only current participants are searched, so a removed participant's code stops working (RF1).
        """
        for participant in self._participants:
            # Exact match only: the code is the participant's key to the game (requisiti §6)
            if participant.code == code:
                return participant
        raise ParticipantNotFoundError("No participant with this code")

    def _find(self, participant_id: str) -> Participant:
        for participant in self._participants:
            if participant.id == participant_id:
                return participant
        raise ParticipantNotFoundError(f"No participant with id '{participant_id}'")
