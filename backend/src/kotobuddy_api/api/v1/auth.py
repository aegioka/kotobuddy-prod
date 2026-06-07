from __future__ import annotations

from urllib.parse import urlencode
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.config.security import get_session_cookie_config
from kotobuddy_api.config.settings import get_settings
from kotobuddy_api.integrations.oauth.google import (
    GoogleOAuthConfigurationError,
    GoogleOAuthError,
)
from kotobuddy_api.repositories.oauth_accounts import OAuthAccountRepository
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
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
from kotobuddy_api.services.auth.oauth_google import (
    build_google_start_url,
    handle_google_callback,
    parse_oauth_state,
    resolve_google_user,
    sanitize_frontend_origin,
)
from kotobuddy_api.services.auth.sessions import invalidate_session, issue_session
from kotobuddy_api.services.billing.entitlements import start_trial
from kotobuddy_api.services.billing.entitlements import ensure_initial_billing_state

router = APIRouter()


def set_session_cookie(response: Response, *, token: str) -> None:
    settings = get_settings()
    cookie_config = get_session_cookie_config(settings)
    response.set_cookie(
        key=cookie_config.name,
        value=token,
        domain=cookie_config.domain,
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
        domain=cookie_config.domain,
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


def build_frontend_auth_redirect(
    *,
    entry: str,
    frontend_base_url: str,
    oauth_error: str | None = None,
    redirect_to: str | None = None,
) -> str:
    path = "/register" if entry == "register" else "/login"
    query: dict[str, str] = {}
    if oauth_error:
        query["oauthError"] = oauth_error
    if redirect_to:
        query["redirectTo"] = redirect_to

    base_url = frontend_base_url.rstrip("/")
    if not query:
        return f"{base_url}{path}"

    return f"{base_url}{path}?{urlencode(query)}"


def derive_frontend_base_url(request: Request, settings) -> str:
    origin_candidate = sanitize_frontend_origin(request.headers.get("origin"))
    if origin_candidate is not None:
        return origin_candidate

    referer = request.headers.get("referer")
    if referer:
        parsed_referer = urlsplit(referer)
        referer_origin = sanitize_frontend_origin(
            f"{parsed_referer.scheme}://{parsed_referer.netloc}"
        )
        if referer_origin is not None:
            return referer_origin

    configured = sanitize_frontend_origin(settings.frontend_url)
    if configured is not None:
        parsed = urlsplit(configured)
        hostname = (parsed.hostname or "").lower()
        if settings.app_env != "production" or hostname not in {"localhost", "127.0.0.1", "::1"}:
            return configured

    host = request.headers.get("x-forwarded-host") or request.url.hostname or ""
    scheme = request.headers.get("x-forwarded-proto") or request.url.scheme
    if host.startswith("api."):
        derived = sanitize_frontend_origin(f"{scheme}://{host.removeprefix('api.')}")
        if derived is not None:
            return derived

    return configured or "http://localhost:3000"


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
    await start_trial(SubscriptionRepository(session), user_id=user.id)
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
    await ensure_initial_billing_state(SubscriptionRepository(session), user_id=user.id)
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


@router.get("/google/start")
async def google_start(
    request: Request,
    entry: str = Query(default="login"),
    redirect_to: str = Query(default="/dashboard", alias="redirectTo"),
) -> RedirectResponse:
    settings = get_settings()
    frontend_base_url = derive_frontend_base_url(request, settings)
    try:
        authorization_url = build_google_start_url(
            redirect_uri=str(request.url_for("google_callback")),
            entry=entry,
            redirect_to=redirect_to,
            frontend_origin=frontend_base_url,
            settings=settings,
        )
    except GoogleOAuthConfigurationError:
        error_redirect = build_frontend_auth_redirect(
            entry=entry,
            frontend_base_url=frontend_base_url,
            oauth_error="google_unavailable",
            redirect_to=redirect_to,
        )
        return RedirectResponse(url=error_redirect, status_code=status.HTTP_302_FOUND)

    return RedirectResponse(url=authorization_url, status_code=status.HTTP_302_FOUND)


@router.get("/google/callback", name="google_callback")
async def google_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    session: AsyncSession = Depends(db_session),
) -> RedirectResponse:
    settings = get_settings()
    frontend_base_url = derive_frontend_base_url(request, settings)
    parsed_state = parse_oauth_state(state or "", settings=settings)
    fallback_entry = parsed_state.entry if parsed_state else "login"
    fallback_redirect_to = parsed_state.redirect_to if parsed_state else "/dashboard"
    fallback_frontend_base_url = (
        parsed_state.frontend_origin if parsed_state and parsed_state.frontend_origin else frontend_base_url
    )
    if error:
        failure_redirect = build_frontend_auth_redirect(
            entry=fallback_entry,
            frontend_base_url=fallback_frontend_base_url,
            oauth_error="google_sign_in_failed",
            redirect_to=fallback_redirect_to,
        )
        return RedirectResponse(url=failure_redirect, status_code=status.HTTP_302_FOUND)

    try:
        callback = await handle_google_callback(
            code=code,
            state=state,
            redirect_uri=str(request.url_for("google_callback")),
            settings=settings,
        )
        resolution = await resolve_google_user(
            UserRepository(session),
            OAuthAccountRepository(session),
            profile=callback.profile,
        )
        user = resolution.user
        if resolution.created_new_user:
            await start_trial(SubscriptionRepository(session), user_id=user.id)
        else:
            await ensure_initial_billing_state(
                SubscriptionRepository(session),
                user_id=user.id,
            )
        issued_session = await issue_session(
            SessionRepository(session),
            user_id=user.id,
            settings=settings,
        )
        await session.commit()
    except GoogleOAuthConfigurationError:
        failure_redirect = build_frontend_auth_redirect(
            entry=fallback_entry,
            frontend_base_url=fallback_frontend_base_url,
            oauth_error="google_unavailable",
            redirect_to=fallback_redirect_to,
        )
        return RedirectResponse(url=failure_redirect, status_code=status.HTTP_302_FOUND)
    except GoogleOAuthError:
        failure_redirect = build_frontend_auth_redirect(
            entry=fallback_entry,
            frontend_base_url=fallback_frontend_base_url,
            oauth_error="google_sign_in_failed",
            redirect_to=fallback_redirect_to,
        )
        return RedirectResponse(url=failure_redirect, status_code=status.HTTP_302_FOUND)

    success_frontend_base_url = callback.frontend_origin or frontend_base_url
    redirect_response = RedirectResponse(
        url=f"{success_frontend_base_url.rstrip('/')}{callback.redirect_to}",
        status_code=status.HTTP_302_FOUND,
    )
    set_session_cookie(redirect_response, token=issued_session.token)
    return redirect_response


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
