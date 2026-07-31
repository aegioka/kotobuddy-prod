from dataclasses import dataclass

from kotobuddy_api.config.settings import Settings


@dataclass(frozen=True, slots=True)
class SessionCookieConfig:
    name: str
    http_only: bool = True
    same_site: str = "lax"
    path: str = "/"
    secure: bool = False


def get_session_cookie_config(settings: Settings) -> SessionCookieConfig:
    return SessionCookieConfig(
        name=settings.session_cookie_name,
        secure=settings.secure_cookies,
    )
    