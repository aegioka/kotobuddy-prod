from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import secrets

from kotobuddy_api.config.settings import Settings
from kotobuddy_api.db.models.session import Session
from kotobuddy_api.repositories.sessions import SessionRepository


@dataclass(frozen=True, slots=True)
class IssuedSession:
    token: str
    expires_at: datetime
    record: Session


def normalize_utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def hash_session_token(token: str, secret: str) -> str:
    return hmac.new(
        secret.encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def build_session_expiration(settings: Settings) -> datetime:
    return datetime.now(UTC) + timedelta(hours=settings.session_ttl_hours)


async def issue_session(
    session_repository: SessionRepository,
    *,
    user_id: str,
    settings: Settings,
) -> IssuedSession:
    token = secrets.token_urlsafe(32)
    expires_at = build_session_expiration(settings)
    token_hash = hash_session_token(token, settings.session_secret)
    record = await session_repository.create_session(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    return IssuedSession(token=token, expires_at=expires_at, record=record)


async def invalidate_session(
    session_repository: SessionRepository,
    *,
    raw_token: str,
    settings: Settings,
) -> None:
    token_hash = hash_session_token(raw_token, settings.session_secret)
    await session_repository.delete_by_token_hash(token_hash)


async def resolve_active_session(
    session_repository: SessionRepository,
    *,
    raw_token: str,
    settings: Settings,
) -> Session | None:
    token_hash = hash_session_token(raw_token, settings.session_secret)
    auth_session = await session_repository.get_by_token_hash(token_hash)
    if auth_session is None:
        return None

    if normalize_utc_datetime(auth_session.expires_at) <= datetime.now(UTC):
        return None

    return auth_session
