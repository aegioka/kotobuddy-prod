from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy import select

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.v1 import auth as auth_routes
from kotobuddy_api.config.settings import Settings, get_settings
from kotobuddy_api.db import models  # noqa: F401
from kotobuddy_api.db.base import Base
from kotobuddy_api.db.models.oauth_account import OAuthAccount
from kotobuddy_api.db.models.password_reset_token import PasswordResetToken
from kotobuddy_api.db.models.subscription import Subscription
from kotobuddy_api.db.models.user import User
from kotobuddy_api.integrations.email.sender import EmailDeliveryResult
from kotobuddy_api.integrations.oauth.google import (
    GoogleOAuthConfigurationError,
    GoogleOAuthError,
    GoogleOAuthProfile,
)
from kotobuddy_api.main import app
from kotobuddy_api.services.auth.oauth_google import OAuthCallbackOutcome, build_oauth_state
from kotobuddy_api.repositories.sessions import SessionRepository
from kotobuddy_api.services.auth import password_reset as password_reset_service
from kotobuddy_api.services.auth.sessions import issue_session
from kotobuddy_api.config.security import get_session_cookie_config


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async def override_db_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[db_session] = override_db_session
    app.state.test_session_factory = session_factory

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    delattr(app.state, "test_session_factory")
    await engine.dispose()


async def create_google_only_user(email: str) -> None:
    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        user = User(
            id="google-only-user",
            email=email,
            password_hash=None,
            display_name="Google Only",
        )
        session.add(user)
        session.add(
            OAuthAccount(
                id="google-only-oauth-link",
                user_id=user.id,
                provider="google",
                provider_subject="google-only-subject",
                email=email,
            )
        )
        await session.commit()


@pytest.mark.asyncio
async def test_register_creates_account_and_session_cookie(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["user"]["email"] == "reader@example.com"
    assert payload["user"]["displayName"] == "Reader"
    assert payload["sessionExpiresAt"]
    assert "kotobuddy_session=" in response.headers["set-cookie"]
    assert "HttpOnly" in response.headers["set-cookie"]

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscriptions = (await session.execute(select(Subscription))).scalars().all()

    assert len(subscriptions) == 1
    assert subscriptions[0].status == "trialing"
    assert subscriptions[0].trial_started_at is not None
    assert subscriptions[0].current_period_ends_at is not None


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email(client: AsyncClient) -> None:
    payload = {
        "email": "reader@example.com",
        "password": "very-secret-pass",
        "displayName": "Reader",
    }
    first_response = await client.post("/api/v1/auth/register", json=payload)
    second_response = await client.post("/api/v1/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["code"] == "email_taken"


@pytest.mark.asyncio
async def test_login_returns_session_cookie_for_existing_local_account(
    client: AsyncClient,
) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    client.cookies.clear()

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "reader@example.com", "password": "very-secret-pass"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "reader@example.com"
    assert "kotobuddy_session=" in response.headers["set-cookie"]


@pytest.mark.asyncio
async def test_login_backfills_trial_for_legacy_local_account_without_subscription(
    client: AsyncClient,
) -> None:
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "legacy-reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Legacy Reader",
        },
    )
    assert register_response.status_code == 201
    client.cookies.clear()

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        await session.delete(subscription)
        await session.commit()

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "legacy-reader@example.com", "password": "very-secret-pass"},
    )

    assert response.status_code == 200

    async with session_factory() as session:
        subscriptions = (await session.execute(select(Subscription))).scalars().all()

    assert len(subscriptions) == 1
    assert subscriptions[0].status == "trialing"
    assert subscriptions[0].trial_started_at is not None


@pytest.mark.asyncio
async def test_me_settings_returns_local_account_metadata(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )

    response = await client.get("/api/v1/me/settings")

    assert response.status_code == 200
    payload = response.json()
    assert payload["email"] == "reader@example.com"
    assert payload["displayName"] == "Reader"
    assert payload["hasPasswordLogin"] is True
    assert payload["authProviders"] == []
    assert payload["createdAt"]


@pytest.mark.asyncio
async def test_me_settings_returns_google_only_account_metadata(client: AsyncClient) -> None:
    await create_google_only_user("google-only@example.com")
    session_factory = app.state.test_session_factory
    settings = get_settings()
    async with session_factory() as session:
        issued_session = await issue_session(
            SessionRepository(session),
            user_id="google-only-user",
            settings=settings,
        )
        await session.commit()

    cookie_config = get_session_cookie_config(settings)
    client.cookies.set(cookie_config.name, issued_session.token)

    response = await client.get("/api/v1/me/settings")

    assert response.status_code == 200
    payload = response.json()
    assert payload["email"] == "google-only@example.com"
    assert payload["displayName"] == "Google Only"
    assert payload["hasPasswordLogin"] is False
    assert payload["authProviders"] == ["google"]
    assert payload["createdAt"]


@pytest.mark.asyncio
async def test_login_rejects_invalid_credentials(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    client.cookies.clear()

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "reader@example.com", "password": "wrong-pass-123"},
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"


@pytest.mark.asyncio
async def test_logout_clears_cookie(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )

    response = await client.post("/api/v1/auth/logout")

    assert response.status_code == 200
    assert response.json()["status"] == "logged_out"
    assert "kotobuddy_session=" in response.headers["set-cookie"]


@pytest.mark.asyncio
async def test_forgot_password_prepares_reset_email_for_local_account(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deliveries: list[tuple[str, str]] = []

    async def capture_reset_email(payload):
        deliveries.append((payload.recipient_email, payload.reset_link))
        return EmailDeliveryResult()

    monkeypatch.setattr(
        password_reset_service.email_sender,
        "send_password_reset_email",
        capture_reset_email,
    )

    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )

    response = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "reader@example.com"},
    )

    assert response.status_code == 202
    assert response.json()["status"] == "reset_requested"
    assert len(deliveries) == 1
    recipient_email, reset_link = deliveries[0]
    assert recipient_email == "reader@example.com"
    assert reset_link.startswith("http://localhost:3000/reset-password?token=")


@pytest.mark.asyncio
async def test_reset_password_replaces_hash_and_invalidates_token(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deliveries: list[str] = []

    async def capture_reset_email(payload):
        deliveries.append(payload.reset_link)
        return EmailDeliveryResult()

    monkeypatch.setattr(
        password_reset_service.email_sender,
        "send_password_reset_email",
        capture_reset_email,
    )

    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    await client.post("/api/v1/auth/forgot-password", json={"email": "reader@example.com"})

    token = deliveries[0].split("token=", maxsplit=1)[1]
    reset_response = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": token,
            "password": "new-secret-pass",
        },
    )

    assert reset_response.status_code == 200
    assert reset_response.json()["status"] == "password_reset"

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "reader@example.com", "password": "new-secret-pass"},
    )
    assert login_response.status_code == 200

    reused_response = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": token,
            "password": "another-secret-pass",
        },
    )
    assert reused_response.status_code == 400
    assert reused_response.json()["code"] == "invalid_reset_token"


@pytest.mark.asyncio
async def test_reset_password_rejects_expired_token(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deliveries: list[str] = []

    async def capture_reset_email(payload):
        deliveries.append(payload.reset_link)
        return EmailDeliveryResult()

    monkeypatch.setattr(
        password_reset_service.email_sender,
        "send_password_reset_email",
        capture_reset_email,
    )

    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    await client.post("/api/v1/auth/forgot-password", json={"email": "reader@example.com"})

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        token = (
            await session.execute(select(PasswordResetToken))
        ).scalar_one()
        token.expires_at = datetime.now(UTC) - timedelta(minutes=1)
        await session.commit()

    reset_response = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": deliveries[0].split("token=", maxsplit=1)[1],
            "password": "new-secret-pass",
        },
    )

    assert reset_response.status_code == 400
    assert reset_response.json()["code"] == "invalid_reset_token"


@pytest.mark.asyncio
async def test_forgot_password_is_safe_for_google_only_account(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deliveries: list[str] = []

    async def capture_reset_email(payload):
        deliveries.append(payload.reset_link)
        return EmailDeliveryResult()

    monkeypatch.setattr(
        password_reset_service.email_sender,
        "send_password_reset_email",
        capture_reset_email,
    )
    await create_google_only_user("google-only@example.com")

    response = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "google-only@example.com"},
    )

    assert response.status_code == 202
    assert response.json()["status"] == "reset_requested"
    assert deliveries == []


@pytest.mark.asyncio
async def test_reset_password_is_safe_for_unknown_token(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "not-a-real-token-value.but-long-enough.segment",
            "password": "new-secret-pass",
        },
    )

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_reset_token"


@pytest.mark.asyncio
async def test_google_callback_creates_unified_account_and_session_cookie(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_handle_google_callback(**_kwargs):
        return OAuthCallbackOutcome(
            entry="login",
            redirect_to="/dashboard",
            frontend_origin=None,
            profile=GoogleOAuthProfile(
                subject="google-subject-1",
                email="reader@example.com",
                display_name="Reader",
            ),
        )

    monkeypatch.setattr(auth_routes, "handle_google_callback", fake_handle_google_callback)

    response = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "oauth-code", "state": "unused-state"},
    )

    assert response.status_code == 302
    assert response.headers["location"] == "http://localhost:3000/dashboard"
    assert "kotobuddy_session=" in response.headers["set-cookie"]

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        users = (await session.execute(select(User))).scalars().all()
        oauth_accounts = (await session.execute(select(OAuthAccount))).scalars().all()
        subscriptions = (await session.execute(select(Subscription))).scalars().all()

    assert len(users) == 1
    assert users[0].email == "reader@example.com"
    assert users[0].password_hash is None
    assert len(oauth_accounts) == 1
    assert oauth_accounts[0].provider == "google"
    assert oauth_accounts[0].user_id == users[0].id
    assert len(subscriptions) == 1
    assert subscriptions[0].user_id == users[0].id
    assert subscriptions[0].status == "trialing"


@pytest.mark.asyncio
async def test_google_callback_links_existing_local_account_by_email(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    existing_user_id = register_response.json()["user"]["id"]
    client.cookies.clear()

    async def fake_handle_google_callback(**_kwargs):
        return OAuthCallbackOutcome(
            entry="login",
            redirect_to="/dashboard",
            frontend_origin=None,
            profile=GoogleOAuthProfile(
                subject="google-subject-2",
                email="reader@example.com",
                display_name="Reader Google",
            ),
        )

    monkeypatch.setattr(auth_routes, "handle_google_callback", fake_handle_google_callback)

    response = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "oauth-code", "state": "unused-state"},
    )

    assert response.status_code == 302
    assert response.headers["location"] == "http://localhost:3000/dashboard"
    assert "kotobuddy_session=" in response.headers["set-cookie"]

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        users = (await session.execute(select(User))).scalars().all()
        oauth_accounts = (await session.execute(select(OAuthAccount))).scalars().all()
        subscriptions = (await session.execute(select(Subscription))).scalars().all()

    assert len(users) == 1
    assert users[0].id == existing_user_id
    assert users[0].password_hash is not None
    assert len(oauth_accounts) == 1
    assert oauth_accounts[0].user_id == existing_user_id
    assert len(subscriptions) == 1


@pytest.mark.asyncio
async def test_google_callback_backfills_trial_for_existing_google_only_account(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await create_google_only_user("google-only@example.com")

    async def fake_handle_google_callback(**_kwargs):
        return OAuthCallbackOutcome(
            entry="login",
            redirect_to="/dashboard",
            frontend_origin=None,
            profile=GoogleOAuthProfile(
                subject="google-only-subject",
                email="google-only@example.com",
                display_name="Google Only",
            ),
        )

    monkeypatch.setattr(auth_routes, "handle_google_callback", fake_handle_google_callback)

    response = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "oauth-code", "state": "unused-state"},
    )

    assert response.status_code == 302
    assert response.headers["location"] == "http://localhost:3000/dashboard"

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscriptions = (await session.execute(select(Subscription))).scalars().all()

    assert len(subscriptions) == 1
    assert subscriptions[0].status == "trialing"
    assert subscriptions[0].trial_started_at is not None


@pytest.mark.asyncio
async def test_google_start_redirects_to_retry_safe_error_when_unavailable(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_build_google_start_url(**_kwargs):
        raise GoogleOAuthConfigurationError("Google OAuth is not configured.")

    monkeypatch.setattr(auth_routes, "build_google_start_url", fake_build_google_start_url)

    response = await client.get(
        "/api/v1/auth/google/start",
        params={"entry": "register", "redirectTo": "/reader"},
    )

    assert response.status_code == 302
    assert (
        response.headers["location"]
        == "http://localhost:3000/register?oauthError=google_unavailable&redirectTo=%2Freader"
    )


@pytest.mark.asyncio
async def test_google_start_uses_request_frontend_origin_when_config_is_unavailable(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_build_google_start_url(**_kwargs):
        raise GoogleOAuthConfigurationError("Google OAuth is not configured.")

    monkeypatch.setattr(auth_routes, "build_google_start_url", fake_build_google_start_url)

    response = await client.get(
        "/api/v1/auth/google/start",
        params={"entry": "register", "redirectTo": "/reader"},
        headers={"referer": "https://kotobuddy.com/register"},
    )

    assert response.status_code == 302
    assert (
        response.headers["location"]
        == "https://kotobuddy.com/register?oauthError=google_unavailable&redirectTo=%2Freader"
    )


@pytest.mark.asyncio
async def test_google_callback_redirects_to_retry_safe_error_on_provider_failure(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    signed_state = build_oauth_state(
        entry="register",
        redirect_to="/reader",
        frontend_origin=None,
        settings=settings,
    )

    async def fake_handle_google_callback(**_kwargs):
        raise GoogleOAuthError("Google sign-in could not be completed.")

    monkeypatch.setattr(auth_routes, "handle_google_callback", fake_handle_google_callback)

    response = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "oauth-code", "state": signed_state},
    )

    assert response.status_code == 302
    assert (
        response.headers["location"]
        == "http://localhost:3000/register?oauthError=google_sign_in_failed&redirectTo=%2Freader"
    )


@pytest.mark.asyncio
async def test_google_callback_uses_state_frontend_origin_for_error_redirect(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    signed_state = build_oauth_state(
        entry="register",
        redirect_to="/reader",
        frontend_origin="https://kotobuddy.com",
        settings=settings,
    )

    async def fake_handle_google_callback(**_kwargs):
        raise GoogleOAuthError("Google sign-in could not be completed.")

    monkeypatch.setattr(auth_routes, "handle_google_callback", fake_handle_google_callback)

    response = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "oauth-code", "state": signed_state},
    )

    assert response.status_code == 302
    assert (
        response.headers["location"]
        == "https://kotobuddy.com/register?oauthError=google_sign_in_failed&redirectTo=%2Freader"
    )


def test_production_settings_reject_localhost_frontend_url() -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            frontend_url="http://localhost:3000",
            session_secret="secret",
        )


def test_production_cookie_domain_uses_parent_domain() -> None:
    settings = Settings(
        app_env="production",
        frontend_url="https://kotobuddy.com",
        cors_origins="https://kotobuddy.com,https://www.kotobuddy.com",
        session_secret="secret",
        secure_cookies=True,
    )

    cookie_config = get_session_cookie_config(settings)

    assert cookie_config.domain == "kotobuddy.com"


def test_production_cookie_domain_strips_www_prefix() -> None:
    settings = Settings(
        app_env="production",
        frontend_url="https://www.kotobuddy.com",
        cors_origins="https://www.kotobuddy.com",
        session_secret="secret",
        secure_cookies=True,
    )

    cookie_config = get_session_cookie_config(settings)

    assert cookie_config.domain == "kotobuddy.com"
