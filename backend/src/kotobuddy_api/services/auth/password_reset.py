from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import secrets

from starlette import status

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.config.settings import Settings
from kotobuddy_api.integrations.email import sender as email_sender
from kotobuddy_api.integrations.email.sender import PasswordResetEmailPayload
from kotobuddy_api.repositories.password_reset_tokens import PasswordResetTokenRepository
from kotobuddy_api.repositories.sessions import SessionRepository
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.schemas.auth import ForgotPasswordRequest, ResetPasswordRequest
from kotobuddy_api.services.auth.password_auth import hash_password, normalize_email


@dataclass(frozen=True, slots=True)
class IssuedPasswordResetToken:
    token: str
    expires_at: datetime


def hash_reset_secret(secret: str, *, signing_secret: str) -> str:
    return hmac.new(
        signing_secret.encode("utf-8"),
        secret.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def sign_reset_token_body(body: str, *, signing_secret: str) -> str:
    return hmac.new(
        signing_secret.encode("utf-8"),
        body.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def build_signed_reset_token(*, token_id: str, secret: str, signing_secret: str) -> str:
    body = f"{token_id}.{secret}"
    signature = sign_reset_token_body(body, signing_secret=signing_secret)
    return f"{body}.{signature}"


def parse_signed_reset_token(token: str, *, signing_secret: str) -> tuple[str, str] | None:
    parts = token.split(".")
    if len(parts) != 3:
        return None

    token_id, secret, signature = parts
    body = f"{token_id}.{secret}"
    expected_signature = sign_reset_token_body(body, signing_secret=signing_secret)
    if not hmac.compare_digest(signature, expected_signature):
        return None

    return token_id, secret


def build_reset_expiration(settings: Settings) -> datetime:
    return datetime.now(UTC) + timedelta(minutes=settings.password_reset_ttl_minutes)


def coerce_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


async def issue_password_reset_token(
    repository: PasswordResetTokenRepository,
    *,
    user_id: str,
    settings: Settings,
) -> IssuedPasswordResetToken:
    secret = secrets.token_urlsafe(24)
    expires_at = build_reset_expiration(settings)
    token_hash = hash_reset_secret(secret, signing_secret=settings.session_secret)
    record = await repository.create_token(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    token = build_signed_reset_token(
        token_id=record.id,
        secret=secret,
        signing_secret=settings.session_secret,
    )
    return IssuedPasswordResetToken(token=token, expires_at=expires_at)


async def request_password_reset(
    user_repository: UserRepository,
    token_repository: PasswordResetTokenRepository,
    *,
    payload: ForgotPasswordRequest,
    settings: Settings,
) -> None:
    user = await user_repository.get_by_email(normalize_email(payload.email))
    if user is None or user.password_hash is None:
        return

    issued_token = await issue_password_reset_token(
        token_repository,
        user_id=user.id,
        settings=settings,
    )
    reset_link = (
        f"{settings.frontend_url}/reset-password?token={issued_token.token}"
    )
    await email_sender.send_password_reset_email(
        PasswordResetEmailPayload(
            recipient_email=user.email,
            reset_link=reset_link,
        )
    )


async def reset_password(
    user_repository: UserRepository,
    token_repository: PasswordResetTokenRepository,
    session_repository: SessionRepository,
    *,
    payload: ResetPasswordRequest,
    settings: Settings,
) -> None:
    parsed_token = parse_signed_reset_token(
        payload.token,
        signing_secret=settings.session_secret,
    )
    if parsed_token is None:
        raise ApiError(
            code="invalid_reset_token",
            message="The reset link is invalid or has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    token_id, secret = parsed_token
    token_hash = hash_reset_secret(secret, signing_secret=settings.session_secret)
    token = await token_repository.get_by_id_and_hash(
        token_id=token_id,
        token_hash=token_hash,
    )
    if (
        token is None
        or token.used_at is not None
        or coerce_utc(token.expires_at) <= datetime.now(UTC)
    ):
        raise ApiError(
            code="invalid_reset_token",
            message="The reset link is invalid or has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    user = await user_repository.get_by_id(token.user_id)
    if user is None or user.password_hash is None:
        raise ApiError(
            code="invalid_reset_token",
            message="The reset link is invalid or has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    await user_repository.update_password_hash(
        user,
        password_hash=hash_password(payload.password),
    )
    await token_repository.mark_used(token, used_at=datetime.now(UTC))
    await session_repository.delete_by_user_id(user.id)
