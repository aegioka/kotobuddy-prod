from __future__ import annotations

from pwdlib import PasswordHash
from starlette import status

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.schemas.auth import LoginRequest, RegisterRequest

password_hasher = PasswordHash.recommended()


def normalize_email(email: str) -> str:
    return email.strip().lower()


def normalize_display_name(display_name: str | None) -> str | None:
    if display_name is None:
        return None

    normalized = display_name.strip()
    return normalized or None


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


async def register_local_account(
    user_repository: UserRepository,
    payload: RegisterRequest,
):
    normalized_email = normalize_email(payload.email)
    existing_user = await user_repository.get_by_email(normalized_email)
    if existing_user is not None:
        raise ApiError(
            code="email_taken",
            message="An account with that email already exists.",
            status_code=status.HTTP_409_CONFLICT,
        )

    return await user_repository.create_local_user(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        display_name=normalize_display_name(payload.display_name),
    )


async def authenticate_local_account(
    user_repository: UserRepository,
    payload: LoginRequest,
):
    normalized_email = normalize_email(payload.email)
    user = await user_repository.get_by_email(normalized_email)
    if user is None or user.password_hash is None:
        raise ApiError(
            code="invalid_credentials",
            message="The email or password was incorrect.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    if not verify_password(payload.password, user.password_hash):
        raise ApiError(
            code="invalid_credentials",
            message="The email or password was incorrect.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    return user
