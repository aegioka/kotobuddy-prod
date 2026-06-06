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


async def register_and_entitle_user(client: AsyncClient, email: str) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    assert response.status_code == 201

    trial_response = await client.post("/api/v1/billing/trial/start")
    assert trial_response.status_code == 201


@pytest.mark.asyncio
async def test_create_folder_returns_user_owned_summary(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")

    response = await client.post("/api/v1/folders", json={"name": "Norwegian Wood"})

    assert response.status_code == 201
    payload = response.json()
    assert payload["name"] == "Norwegian Wood"
    assert payload["textCount"] == 0
    assert payload["id"]


@pytest.mark.asyncio
async def test_list_folders_only_returns_authenticated_users_folders(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    await client.post("/api/v1/folders", json={"name": "Norwegian Wood"})
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    response = await client.get("/api/v1/folders")

    assert response.status_code == 200
    assert response.json()["items"] == []
