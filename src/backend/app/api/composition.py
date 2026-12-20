"""Composition root: builds once the objects the API needs and exposes them as FastAPI dependencies.

This is the only place to change to swap the in-memory repository for another adapter.
"""

import hashlib
import hmac
import os
from dataclasses import dataclass

from app.adapters.in_memory_game_repository import InMemoryGameRepository
from app.services.game_service import GameService


@dataclass(frozen=True)
class AdminSettings:
    """Credentials of the only admin and the value their cookie must have (doc/dominio.md §4)."""

    username: str
    password: str
    cookie_value: str


def admin_cookie_value(password: str, salt: str) -> str:
    """HMAC of the password keyed with the salt: only who knows both can compute it."""
    return hmac.new(salt.encode(), password.encode(), hashlib.sha256).hexdigest()


def admin_settings_from_env() -> AdminSettings:
    """Reads the admin configuration; the defaults are for development only."""
    username = os.environ.get("ADMIN_USERNAME", "admin")
    password = os.environ.get("ADMIN_PASSWORD", "admin")
    salt = os.environ.get("ADMIN_SALT", "development-salt")
    return AdminSettings(username, password, admin_cookie_value(password, salt))


# Built once per process: the service lock protects the game only if there is a single service
_game_service = GameService(InMemoryGameRepository())
_admin_settings = admin_settings_from_env()


def get_game_service() -> GameService:
    return _game_service


def get_admin_settings() -> AdminSettings:
    return _admin_settings
