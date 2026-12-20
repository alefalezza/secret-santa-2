"""Application entry point: creates the FastAPI app, registers the routers and the error handlers."""

from fastapi import FastAPI

from app.api import game
from app.api.errors import add_error_handlers

app = FastAPI(title="Secret Santa")

app.include_router(game.router)
add_error_handlers(app)
