from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.db import models  # noqa: F401
from kotobuddy_api.db.base import Base
from kotobuddy_api.main import app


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

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    await engine.dispose()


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
