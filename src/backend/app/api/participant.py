"""Endpoints of the `participant` tag of the contract: registration, login with the code, own recipient, draw."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.composition import get_game_service
from app.api.generated.models.error import Error
from app.api.generated.models.login_request import LoginRequest
from app.api.generated.models.participant import Participant
from app.api.generated.models.registered_participant import RegisteredParticipant
from app.api.generated.models.registration_request import RegistrationRequest
from app.api.security import PARTICIPANT_COOKIE, set_session_cookie
from app.services.game_service import GameService

router = APIRouter(tags=["participant"])


@router.post(
    "/participants",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_409_CONFLICT: {"model": Error}},
)
def register(
    request: RegistrationRequest,
    response: Response,
    service: Annotated[GameService, Depends(get_game_service)],
) -> RegisteredParticipant:
    participant = service.register(request.name)
    # Reached only if the registration succeeded: a refused one sets no cookie
    set_session_cookie(response, PARTICIPANT_COOKIE, participant.code)
    # The only response with the personal code (requisiti §6)
    return RegisteredParticipant(id=participant.id, name=participant.name, code=participant.code)


@router.post("/session", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def login(
    request: LoginRequest,
    response: Response,
    service: Annotated[GameService, Depends(get_game_service)],
) -> Participant:
    participant = service.login(request.code)
    # The same cookie as the registration: from now on this browser is recognized (UC8)
    set_session_cookie(response, PARTICIPANT_COOKIE, participant.code)
    return Participant(id=participant.id, name=participant.name)
