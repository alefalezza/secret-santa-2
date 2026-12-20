"""Cookies that recognize who is calling: setting them, and dependencies that check them (doc/dominio.md §4)."""

import hmac
from typing import Annotated

from fastapi import Depends, Response, Security
from fastapi.security import APIKeyCookie

from app.api.composition import AdminSettings, get_admin_settings
from app.api.errors import NotAuthenticatedError

PARTICIPANT_COOKIE = "participant_code"
ADMIN_COOKIE = "admin_session"

# Same names as the securitySchemes of the contract, so /docs shows the same schemes.
# auto_error=False: a missing cookie becomes our 401 with an error code, not FastAPI's 403
participant_cookie = APIKeyCookie(
    name=PARTICIPANT_COOKIE, scheme_name="participantCookie", auto_error=False
)
admin_cookie = APIKeyCookie(name=ADMIN_COOKIE, scheme_name="adminCookie", auto_error=False)


def set_session_cookie(response: Response, name: str, value: str) -> None:
    """Sets a cookie that JavaScript cannot read and that other sites do not send (requisiti §6)."""
    response.set_cookie(name, value, httponly=True, samesite="lax", path="/")


def participant_code(cookie: Annotated[str | None, Security(participant_cookie)]) -> str:
    """Dependency of the participant endpoints: the personal code read from the cookie.

    It does not check that the code exists: the service does, and a removed participant
    gets 404 like any unknown code (RF1).
    """
    if cookie is None:
        raise NotAuthenticatedError("Participant cookie required")
    return cookie


def same_secret(given: str, expected: str) -> bool:
    """Constant-time comparison: the time taken does not reveal how much of `given` is right."""
    return hmac.compare_digest(given.encode(), expected.encode())


def check_admin_credentials(username: str, password: str, settings: AdminSettings) -> bool:
    # Both comparisons always run, so the time does not reveal which one failed
    username_ok = same_secret(username, settings.username)
    password_ok = same_secret(password, settings.password)
    return username_ok and password_ok


def require_admin(
    cookie: Annotated[str | None, Security(admin_cookie)],
    settings: Annotated[AdminSettings, Depends(get_admin_settings)],
) -> None:
    """Dependency of every admin endpoint except the login."""
    if cookie is None or not same_secret(cookie, settings.cookie_value):
        raise NotAuthenticatedError("Admin login required")
