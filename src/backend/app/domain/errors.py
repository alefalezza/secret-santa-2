"""Domain errors: raised by `Game` when an operation violates a game rule."""


class GameError(Exception):
    """Base class for all domain errors, so the API layer can translate them uniformly."""


class RegistrationClosedError(GameError):
    """Raised when someone tries to register while registration is closed."""


class DuplicateNameError(GameError):
    """Raised when the chosen name is already used by another participant (invariant I5)."""


class DrawClosedError(GameError):
    """Raised when someone tries to draw while the draw is closed."""


class ParticipantNotFoundError(GameError):
    """Raised when an operation refers to someone who is not in the game (invariant I4)."""


class AlreadyDrewError(GameError):
    """Raised when a participant who has already drawn tries to draw again (RB3)."""


class NoRecipientAvailableError(GameError):
    """Raised when no recipient can be drawn without breaking the rules (RB1, RB4)."""
