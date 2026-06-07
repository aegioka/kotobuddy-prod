from functools import lru_cache
from urllib.parse import urlsplit

from pydantic import computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="KOTOBUDDY_",
        extra="ignore",
    )

    app_name: str = "Kotobuddy API"
    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    frontend_url: str = "http://localhost:3000"
    cors_origins: str = "http://localhost:3000"
    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/kotobuddy"
    )
    session_secret: str = "change-me"
    session_cookie_name: str = "kotobuddy_session"
    session_ttl_hours: int = 720
    password_reset_ttl_minutes: int = 30
    secure_cookies: bool = False
    google_client_id: str | None = None
    google_client_secret: str | None = None
    stripe_secret_key: str | None = None
    stripe_price_id: str | None = None
    stripe_webhook_secret: str | None = None
    email_from: str = "no-reply@example.com"

    @model_validator(mode="after")
    def validate_production_frontend_url(self) -> "Settings":
        parsed = urlsplit(self.frontend_url)
        hostname = (parsed.hostname or "").lower()
        is_local_host = hostname in {"localhost", "127.0.0.1", "::1"}
        if self.app_env == "production" and is_local_host:
            raise ValueError(
                "KOTOBUDDY_FRONTEND_URL cannot point to localhost in production."
            )

        return self

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cors_origins_list(self) -> list[str]:
        if not self.cors_origins:
            return []

        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
