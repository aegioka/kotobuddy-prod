from dataclasses import dataclass

from kotobuddy_api.config.settings import Settings


@dataclass(frozen=True, slots=True)
class SessionCookieConfig:
    name: str
    max_age: int
    http_only: bool = True
    same_site: str = "lax"
    path: str = "/"
    secure: bool = False


def get_session_cookie_config(settings: Settings) -> SessionCookieConfig:
    return SessionCookieConfig(
        name=settings.session_cookie_name,
        max_age=settings.session_ttl_hours * 60 * 60,
        secure=settings.secure_cookies,
    )
