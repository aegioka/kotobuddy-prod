from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit

from kotobuddy_api.config.settings import Settings


@dataclass(frozen=True, slots=True)
class SessionCookieConfig:
    name: str
    domain: str | None
    max_age: int
    http_only: bool = True
    same_site: str = "lax"
    path: str = "/"
    secure: bool = False


def derive_cookie_domain(settings: Settings) -> str | None:
    parsed = urlsplit(settings.frontend_url)
    hostname = (parsed.hostname or "").lower()
    if not hostname or hostname in {"localhost", "127.0.0.1", "::1"}:
        return None

    if hostname.startswith("www."):
        hostname = hostname.removeprefix("www.")

    return hostname


def get_session_cookie_config(settings: Settings) -> SessionCookieConfig:
    return SessionCookieConfig(
        name=settings.session_cookie_name,
        domain=derive_cookie_domain(settings) if settings.app_env == "production" else None,
        max_age=settings.session_ttl_hours * 60 * 60,
        secure=settings.secure_cookies,
    )
