"""Errors of the API and their translation into HTTP error responses (doc/dominio.md §4)."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api.generated.models.error import Error
from app.api.generated.models.error_code import ErrorCode
from app.domain.errors import (
    AlreadyDrewError,
    DrawClosedError,
    DuplicateNameError,
    NoRecipientAvailableError,
    ParticipantNotFoundError,
    RegistrationClosedError,
)


class NotAuthenticatedError(Exception):
    """Raised when a request lacks the cookie it needs, or the admin cookie is not valid."""


class InvalidCredentialsError(Exception):
    """Raised when the admin logs in with a wrong username or password."""


# The only place where an error becomes a status code and an error code:
# the domain errors, then the access errors of the API
ERROR_RESPONSES: dict[type[Exception], tuple[int, ErrorCode]] = {
    ParticipantNotFoundError: (status.HTTP_404_NOT_FOUND, ErrorCode.PARTICIPANT_NOT_FOUND),
    RegistrationClosedError: (status.HTTP_409_CONFLICT, ErrorCode.REGISTRATION_CLOSED),
    DuplicateNameError: (status.HTTP_409_CONFLICT, ErrorCode.DUPLICATE_NAME),
    DrawClosedError: (status.HTTP_409_CONFLICT, ErrorCode.DRAW_CLOSED),
    AlreadyDrewError: (status.HTTP_409_CONFLICT, ErrorCode.ALREADY_DREW),
    NoRecipientAvailableError: (status.HTTP_409_CONFLICT, ErrorCode.NO_RECIPIENT_AVAILABLE),
    NotAuthenticatedError: (status.HTTP_401_UNAUTHORIZED, ErrorCode.NOT_AUTHENTICATED),
    InvalidCredentialsError: (status.HTTP_401_UNAUTHORIZED, ErrorCode.INVALID_CREDENTIALS),
}


def error_response(status_code: int, error_code: ErrorCode, detail: str) -> JSONResponse:
    """An error response with the `Error` body of the contract."""
    body = Error(detail=detail, error_code=error_code)
    return JSONResponse(body.model_dump(mode="json"), status_code=status_code)


def error_handler(request: Request, error: Exception) -> JSONResponse:
    status_code, error_code = ERROR_RESPONSES[type(error)]
    return error_response(status_code, error_code, str(error))


def add_error_handlers(app: FastAPI) -> None:
    """Registers the handlers on the app, so endpoints never need try/except."""
    for error_type in ERROR_RESPONSES:
        app.add_exception_handler(error_type, error_handler)
