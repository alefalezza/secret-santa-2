"""Endpoints of the `game` tag of the contract: health check and public state of the game."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.composition import get_game_service
from app.api.generated.models.game_state import GameState
from app.api.generated.models.health import Health
from app.services.game_service import GameService

router = APIRouter(tags=["game"])


@router.get("/health")
def get_health() -> Health:
    return Health(status="ok")


@router.get("/game")
def get_game(service: Annotated[GameService, Depends(get_game_service)]) -> GameState:
    state = service.state()
    return GameState(registration_open=state.registration_open, draw_open=state.draw_open)
