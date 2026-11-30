"""Domain errors: raised by `Game` when an operation violates a game rule."""


class GameError(Exception):
    """Base class for all domain errors, so the API layer can translate them uniformly."""


class RegistrationClosedError(GameError):
    """Raised when someone tries to register while registration is closed."""


class DuplicateNameError(GameError):
    """Raised when the chosen name is already used by another participant (invariant I5)."""
