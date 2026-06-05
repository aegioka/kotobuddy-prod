from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import httpx


GOOGLE_AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://openidconnect.googleapis.com/v1/userinfo"


class GoogleOAuthError(Exception):
    pass


class GoogleOAuthConfigurationError(GoogleOAuthError):
    pass


@dataclass(frozen=True, slots=True)
class GoogleOAuthProfile:
    subject: str
    email: str
    display_name: str | None


def build_google_authorization_url(
    *,
    client_id: str | None,
    redirect_uri: str,
    state: str,
) -> str:
    if not client_id:
        raise GoogleOAuthConfigurationError("Google OAuth is not configured.")

    query = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "prompt": "select_account",
            "access_type": "online",
        }
    )
    return f"{GOOGLE_AUTHORIZATION_ENDPOINT}?{query}"


async def exchange_google_code(
    *,
    client_id: str | None,
    client_secret: str | None,
    code: str,
    redirect_uri: str,
) -> dict[str, Any]:
    if not client_id or not client_secret:
        raise GoogleOAuthConfigurationError("Google OAuth is not configured.")

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            GOOGLE_TOKEN_ENDPOINT,
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": redirect_uri,
            },
        )

    if response.status_code >= 400:
        raise GoogleOAuthError("Google sign-in could not be completed.")

    return response.json()


async def fetch_google_profile(*, access_token: str) -> GoogleOAuthProfile:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            GOOGLE_USERINFO_ENDPOINT,
            headers={"Authorization": f"Bearer {access_token}"},
        )

    if response.status_code >= 400:
        raise GoogleOAuthError("Google sign-in could not be completed.")

    payload = response.json()
    email = payload.get("email")
    subject = payload.get("sub")
    email_verified = payload.get("email_verified")

    if not subject or not email or email_verified is False:
        raise GoogleOAuthError("Google sign-in could not be completed.")

    return GoogleOAuthProfile(
        subject=subject,
        email=email,
        display_name=payload.get("name"),
    )
