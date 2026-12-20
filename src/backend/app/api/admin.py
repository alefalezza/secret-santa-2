"""Endpoints of the `admin` tag of the contract: admin login, phases, participants and removal."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status

from app.api.composition import AdminSettings, get_admin_settings, get_game_service
from app.api.errors import InvalidCredentialsError
from app.api.generated.models.admin_game import AdminGame
from app.api.generated.models.admin_login_request import AdminLoginRequest
from app.api.generated.models.assignment import Assignment
from app.api.generated.models.error import Error
from app.api.generated.models.game_state import GameState
from app.api.generated.models.participant import Participant
from app.api.generated.models.phase_update import PhaseUpdate
from app.api.generated.models.removal_risk import RemovalRisk
from app.api.security import (
    ADMIN_COOKIE,
    check_admin_credentials,
    require_admin,
    set_session_cookie,
)
from app.services.game_service import GameService

router = APIRouter(prefix="/admin", tags=["admin"])

# Every admin endpoint but the login: no cookie, or a wrong one, gives 401
ADMIN_ONLY = [Depends(require_admin)]
NOT_AUTHENTICATED = {status.HTTP_401_UNAUTHORIZED: {"model": Error}}
NOT_AUTHENTICATED_OR_NOT_FOUND = {
    **NOT_AUTHENTICATED,
    status.HTTP_404_NOT_FOUND: {"model": Error},
}

# The contract names the path parameter `participantId`; the code uses the Python style
ParticipantId = Annotated[str, Path(alias="participantId")]


@router.post(
    "/login",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={status.HTTP_401_UNAUTHORIZED: {"model": Error}},
)
def admin_login(
    credentials: AdminLoginRequest,
    response: Response,
    settings: Annotated[AdminSettings, Depends(get_admin_settings)],
) -> None:
    # The generated model keeps the password in a SecretStr, so it is never printed by mistake
    password = credentials.password.get_secret_value()
    if not check_admin_credentials(credentials.username, password, settings):
        raise InvalidCredentialsError("Wrong username or password")
    set_session_cookie(response, ADMIN_COOKIE, settings.cookie_value)


@router.get("/game", dependencies=ADMIN_ONLY, responses=NOT_AUTHENTICATED)
def get_admin_game(service: Annotated[GameService, Depends(get_game_service)]) -> AdminGame:
    state = service.state()
    view = service.admin_view()
    return AdminGame(
        registration_open=state.registration_open,
        draw_open=state.draw_open,
        # Personal codes are left out on purpose: whoever knows a code can act as that participant
        participants=[Participant(id=p.id, name=p.name) for p in view.participants],
        assignments=[
            Assignment(giver_id=a.giver_id, receiver_id=a.receiver_id) for a in view.assignments
        ],
    )


@router.put("/registration", dependencies=ADMIN_ONLY, responses=NOT_AUTHENTICATED)
def set_registration_open(
    update: PhaseUpdate, service: Annotated[GameService, Depends(get_game_service)]
) -> GameState:
    service.set_registration_open(update.open)
    return game_state(service)


@router.put("/draw", dependencies=ADMIN_ONLY, responses=NOT_AUTHENTICATED)
def set_draw_open(
    update: PhaseUpdate, service: Annotated[GameService, Depends(get_game_service)]
) -> GameState:
    service.set_draw_open(update.open)
    return game_state(service)


@router.get(
    "/participants/{participantId}/removal-risks",
    dependencies=ADMIN_ONLY,
    responses=NOT_AUTHENTICATED_OR_NOT_FOUND,
)
def get_removal_risks(
    participant_id: ParticipantId, service: Annotated[GameService, Depends(get_game_service)]
) -> list[RemovalRisk]:
    # Changes nothing: the admin sees the risks before confirming the removal (RF1 point 4)
    return [RemovalRisk(risk.value) for risk in service.removal_risks(participant_id)]


@router.delete(
    "/participants/{participantId}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=ADMIN_ONLY,
    responses=NOT_AUTHENTICATED_OR_NOT_FOUND,
)
def remove_participant(
    participant_id: ParticipantId, service: Annotated[GameService, Depends(get_game_service)]
) -> None:
    # Always done, whatever the risks (RF1)
    service.remove(participant_id)


def game_state(service: GameService) -> GameState:
    """The state of the phases after a change, as the contract returns it."""
    state = service.state()
    return GameState(registration_open=state.registration_open, draw_open=state.draw_open)
