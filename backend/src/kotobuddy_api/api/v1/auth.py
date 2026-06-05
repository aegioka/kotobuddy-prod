from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.config.security import get_session_cookie_config
from kotobuddy_api.config.settings import get_settings
from kotobuddy_api.repositories.sessions import SessionRepository
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.repositories.password_reset_tokens import PasswordResetTokenRepository
from kotobuddy_api.schemas.auth import (
    AuthSessionResponse,
    AuthUserResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LogoutResponse,
    RegisterRequest,
    ResetPasswordRequest,
    ResetPasswordResponse,
)
from kotobuddy_api.services.auth.password_auth import (
    authenticate_local_account,
    register_local_account,
)
from kotobuddy_api.services.auth.password_reset import (
    request_password_reset,
    reset_password,
)
from kotobuddy_api.services.auth.sessions import invalidate_session, issue_session

router = APIRouter()


def set_session_cookie(response: Response, *, token: str) -> None:
    settings = get_settings()
    cookie_config = get_session_cookie_config(settings)
    response.set_cookie(
        key=cookie_config.name,
        value=token,
        httponly=cookie_config.http_only,
        max_age=cookie_config.max_age,
        path=cookie_config.path,
        samesite=cookie_config.same_site,
        secure=cookie_config.secure,
    )


def clear_session_cookie(response: Response) -> None:
    settings = get_settings()
    cookie_config = get_session_cookie_config(settings)
    response.delete_cookie(
        key=cookie_config.name,
        httponly=cookie_config.http_only,
        path=cookie_config.path,
        samesite=cookie_config.same_site,
        secure=cookie_config.secure,
    )


def build_auth_session_response(
    *,
    user_id: str,
    email: str,
    display_name: str | None,
    session_expires_at,
) -> AuthSessionResponse:
    return AuthSessionResponse(
        user=AuthUserResponse(
            id=user_id,
            email=email,
            display_name=display_name,
        ),
        session_expires_at=session_expires_at,
    )


@router.post(
    "/register",
    response_model=AuthSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    response: Response,
    session: AsyncSession = Depends(db_session),
) -> AuthSessionResponse:
    user_repository = UserRepository(session)
    user = await register_local_account(user_repository, payload)
    issued_session = await issue_session(
        SessionRepository(session),
        user_id=user.id,
        settings=get_settings(),
    )
    await session.commit()

    set_session_cookie(response, token=issued_session.token)
    return build_auth_session_response(
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
        session_expires_at=issued_session.expires_at,
    )


@router.post("/login", response_model=AuthSessionResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(db_session),
) -> AuthSessionResponse:
    user_repository = UserRepository(session)
    user = await authenticate_local_account(user_repository, payload)
    issued_session = await issue_session(
        SessionRepository(session),
        user_id=user.id,
        settings=get_settings(),
    )
    await session.commit()

    set_session_cookie(response, token=issued_session.token)
    return build_auth_session_response(
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
        session_expires_at=issued_session.expires_at,
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(db_session),
) -> LogoutResponse:
    settings = get_settings()
    cookie_config = get_session_cookie_config(settings)
    raw_token = request.cookies.get(cookie_config.name)
    if raw_token:
        await invalidate_session(
            SessionRepository(session),
            raw_token=raw_token,
            settings=settings,
        )
        await session.commit()

    clear_session_cookie(response)
    return LogoutResponse()


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    session: AsyncSession = Depends(db_session),
) -> ForgotPasswordResponse:
    settings = get_settings()
    await request_password_reset(
        UserRepository(session),
        PasswordResetTokenRepository(session),
        payload=payload,
        settings=settings,
    )
    await session.commit()
    return ForgotPasswordResponse()


@router.post("/reset-password", response_model=ResetPasswordResponse)
async def complete_password_reset(
    payload: ResetPasswordRequest,
    session: AsyncSession = Depends(db_session),
) -> ResetPasswordResponse:
    settings = get_settings()
    await reset_password(
        UserRepository(session),
        PasswordResetTokenRepository(session),
        SessionRepository(session),
        payload=payload,
        settings=settings,
    )
    await session.commit()
    return ResetPasswordResponse()
