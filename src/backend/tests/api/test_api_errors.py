"""Tests for the translation of errors into HTTP responses (http-api: Errori distinguibili)."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.errors import InvalidCredentialsError, NotAuthenticatedError, add_error_handlers
from app.domain.errors import (
    AlreadyDrewError,
    DrawClosedError,
    DuplicateNameError,
    NoRecipientAvailableError,
    ParticipantNotFoundError,
    RegistrationClosedError,
)


def client_raising(error: Exception) -> TestClient:
    """A minimal app with the real error handlers and one endpoint that raises `error`."""
    app = FastAPI()
    add_error_handlers(app)

    @app.get("/fail")
    def fail() -> None:
        raise error

    return TestClient(app)


# The table of design.md, written out again: the test fails if the code drifts from it
@pytest.mark.parametrize(
    ("error", "status_code", "error_code"),
    [
        (ParticipantNotFoundError("not found"), 404, "participant_not_found"),
        (RegistrationClosedError("closed"), 409, "registration_closed"),
        (DuplicateNameError("duplicate"), 409, "duplicate_name"),
        (DrawClosedError("closed"), 409, "draw_closed"),
        (AlreadyDrewError("already"), 409, "already_drew"),
        (NoRecipientAvailableError("none"), 409, "no_recipient_available"),
        (NotAuthenticatedError("no cookie"), 401, "not_authenticated"),
        (InvalidCredentialsError("wrong"), 401, "invalid_credentials"),
    ],
)
def test_error_response_has_status_and_error_code_of_the_table_when_an_error_is_raised(
    error: Exception, status_code: int, error_code: str
):
    response = client_raising(error).get("/fail")

    assert response.status_code == status_code
    assert response.json() == {"detail": str(error), "error_code": error_code}
