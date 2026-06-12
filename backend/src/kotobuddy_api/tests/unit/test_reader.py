from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.db import models  # noqa: F401
from kotobuddy_api.db.base import Base
from kotobuddy_api.db.models.subscription import Subscription
from kotobuddy_api.services.language_engine.japanese.engine import JapaneseLanguageEngine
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
    app.state.test_session_factory = session_factory

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    delattr(app.state, "test_session_factory")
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
async def test_reader_analyze_requires_unexpired_entitlement(client: AsyncClient) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.current_period_ends_at = datetime.now(UTC) - timedelta(minutes=1)
        await session.commit()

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
    assert target_token["lemmaReading"] == "ヨム"
    assert target_token["partOfSpeech"].startswith("verb")
    assert target_token["definition"] is not None
    assert "read" in target_token["definition"].lower()
    assert target_token["startIndex"] < target_token["endIndex"]


@pytest.mark.asyncio
async def test_reader_analyze_rejects_blank_text(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": ""},
    )

    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"


@pytest.mark.asyncio
async def test_reader_analyze_rejects_oversized_text(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "あ" * 5001},
    )

    assert response.status_code == 422
    payload = response.json()
    assert payload["code"] == "validation_error"
    assert payload["details"]["errors"][0]["type"] == "string_too_long"


@pytest.mark.asyncio
async def test_reader_analysis_deduplicates_repeated_lookup_targets(monkeypatch) -> None:
    engine = JapaneseLanguageEngine()
    lookup_calls: list[tuple[str, str]] = []

    def fake_lookup_entry(lemma: str, surface: str, *, prefer_kana_only: bool = False):
        lookup_calls.append((lemma, surface))
        return None

    monkeypatch.setattr(
        "kotobuddy_api.services.language_engine.japanese.definitions.lookup_entry",
        fake_lookup_entry,
    )

    await engine.analyze_text("日本語を読みます。読んだこともあります。")

    repeated_read_calls = [call for call in lookup_calls if call[0] == "読む"]
    assert len(repeated_read_calls) == 1


@pytest.mark.asyncio
async def test_reader_analysis_prefers_grammar_definitions_for_common_particles() -> None:
    engine = JapaneseLanguageEngine()

    analyzed = await engine.analyze_text("日本語で読みます。本も学校に行く。")
    by_surface = {token.surface: token for token in analyzed.tokens}

    assert by_surface["で"].definition == "at; in; by; with; using; because of"
    assert by_surface["も"].definition == "also; too; even"
    assert by_surface["に"].definition == "at; in; on; to; toward; for; into"
    assert by_surface["ます"].definition == "polite auxiliary"


@pytest.mark.asyncio
async def test_reader_analysis_keeps_phrase_level_grammar_definitions_readable() -> None:
    engine = JapaneseLanguageEngine()

    analyzed = await engine.analyze_text("年をとるとともに知恵が増える。")
    token = next(token for token in analyzed.tokens if token.surface == "とともに")

    assert token.definition is not None
    assert "together with" in token.definition.lower()


@pytest.mark.asyncio
async def test_reader_analyze_rate_limits_repeated_requests(client: AsyncClient) -> None:
    await register_user(client)

    for _ in range(6):
        response = await client.post(
            "/api/v1/reader/analyze",
            json={"text": "日本語を読みます。"},
        )
        assert response.status_code == 200

    throttled = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )

    assert throttled.status_code == 429
    payload = throttled.json()
    assert payload["code"] == "rate_limit_exceeded"
    assert payload["details"]["bucket"] == "reader_analysis"
