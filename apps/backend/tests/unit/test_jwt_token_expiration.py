from datetime import UTC, datetime, timedelta, timezone
from email.utils import format_datetime
from http.cookies import SimpleCookie
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.apis.v1.auth_routers import login
from app.core import settings
from app.core.utils.jwt.tokens import AccessToken, RefreshToken
from app.schemas.auth import LoginRequest


def test_token_expiration_uses_utc_epoch_for_local_timezone() -> None:
    token = AccessToken()
    local_time = datetime(2026, 11, 30, 12, 0, tzinfo=timezone(timedelta(hours=9)))
    lifetime = timedelta(minutes=60)

    token.set_exp(from_time=local_time, lifetime=lifetime)

    assert token.payload["exp"] == int((local_time + lifetime).timestamp())


def test_refresh_token_lifetime_uses_configured_minutes() -> None:
    assert RefreshToken.lifetime == timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)


class StubToken:
    def __init__(self, value: str, expires_at: int) -> None:
        self.value = value
        self.payload = {"exp": expires_at}

    def __str__(self) -> str:
        return self.value


def test_login_cookie_expires_with_refresh_token() -> None:
    access_expires_at = int(datetime(2026, 12, 1, 1, 0, tzinfo=UTC).timestamp())
    refresh_expires_at = int(datetime(2026, 12, 15, 0, 0, tzinfo=UTC).timestamp())
    auth_service = SimpleNamespace(
        authenticate=AsyncMock(return_value=object()),
        login=AsyncMock(
            return_value={
                "access_token": StubToken("access", access_expires_at),
                "refresh_token": StubToken("refresh", refresh_expires_at),
            }
        ),
    )

    login_call = login(
        LoginRequest(email="student@example.com", password="Password123!"),
        auth_service,
    )
    # AsyncMock completes immediately, so this route unit test needs no Windows event loop.
    with pytest.raises(StopIteration) as completed:
        login_call.send(None)
    response = completed.value.value

    cookies = SimpleCookie()
    cookies.load(response.headers["set-cookie"])
    expected_expiry = format_datetime(datetime.fromtimestamp(refresh_expires_at, tz=UTC), usegmt=True)
    assert cookies["refresh_token"]["expires"] == expected_expiry
    assert cookies["refresh_token"]["expires"] != format_datetime(
        datetime.fromtimestamp(access_expires_at, tz=UTC), usegmt=True
    )
