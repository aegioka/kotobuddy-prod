from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.config.security import get_session_cookie_config
from kotobuddy_api.config.settings import get_settings
from kotobuddy_api.repositories.sessions import SessionRepository
from kotobuddy_api.services.auth.sessions import resolve_active_session


async def require_authenticated_user_id(
    request: Request,
    session: AsyncSession = Depends(db_session),
) -> str:
    settings = get_settings()
    cookie_config = get_session_cookie_config(settings)
    raw_token = request.cookies.get(cookie_config.name)

    if not raw_token:
        raise ApiError(
            code="auth_required",
            message="You need to sign in to continue.",
            status_code=401,
        )

    auth_session = await resolve_active_session(
        SessionRepository(session),
        raw_token=raw_token,
        settings=settings,
    )
    if auth_session is None:
        raise ApiError(
            code="auth_required",
            message="You need to sign in to continue.",
            status_code=401,
        )

    return auth_session.user_id
