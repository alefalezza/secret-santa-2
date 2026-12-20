"""Application entry point: creates the FastAPI app, registers the routers and the error handlers."""

from fastapi import FastAPI

from app.api import admin, game, participant
from app.api.errors import add_error_handlers

app = FastAPI(title="Secret Santa")

app.include_router(game.router)
app.include_router(participant.router)
app.include_router(admin.router)
add_error_handlers(app)
