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


async def register_user(client: AsyncClient, email: str = "reader@example.com") -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "very-secret-pass",
            "displayName": "Reader",
        },
    )
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_reader_analyze_requires_authentication(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )

    assert response.status_code == 401
    assert response.json()["code"] == "auth_required"


@pytest.mark.asyncio
async def test_reader_analyze_requires_entitlement(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )

    assert response.status_code == 403
    assert response.json()["code"] == "entitlement_required"


@pytest.mark.asyncio
async def test_reader_analyze_returns_session_and_tokens_for_entitled_user(
    client: AsyncClient,
) -> None:
    await register_user(client)
    await client.post("/api/v1/billing/trial/start")

    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["sessionId"]
    assert payload["sessionId"] != "pending"
    assert payload["text"] == "日本語を読みます。"
    assert payload["tokens"]
    assert all("surface" in token for token in payload["tokens"])

    target_token = next(token for token in payload["tokens"] if token["surface"] == "読み")
    assert target_token["lemma"] == "読む"
    assert target_token["reading"] == "ヨミ"
    assert target_token["partOfSpeech"].startswith("verb")
    assert target_token["definition"] is not None
    assert "read" in target_token["definition"].lower()
    assert target_token["startIndex"] < target_token["endIndex"]


@pytest.mark.asyncio
async def test_reader_analyze_rejects_blank_text(client: AsyncClient) -> None:
    await register_user(client)
    await client.post("/api/v1/billing/trial/start")

    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": ""},
    )

    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"
