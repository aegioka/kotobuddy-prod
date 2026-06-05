from functools import lru_cache

from pydantic import Field, field_validator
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
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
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

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value

        if not value:
            return []

        return [origin.strip() for origin in value.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
