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
async def test_authenticated_learning_loop_flows_end_to_end(client: AsyncClient) -> None:
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "flow@example.com",
            "password": "very-secret-pass",
            "displayName": "Flow Tester",
        },
    )
    assert register_response.status_code == 201

    billing_response = await client.get("/api/v1/billing/status")
    assert billing_response.status_code == 200
    assert billing_response.json()["isEntitled"] is True
    assert billing_response.json()["status"] == "trialing"

    reader_response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )
    assert reader_response.status_code == 200
    analysis = reader_response.json()
    assert analysis["tokens"]

    target_token = next(token for token in analysis["tokens"] if token["surface"] == "読み")
    save_response = await client.post(
        "/api/v1/texts",
        json={
            "title": "Flow text",
            "text": analysis["text"],
            "folderId": None,
            "newFolderName": None,
            "tokens": [
                {
                    "surface": token["surface"],
                    "lemma": token["lemma"],
                    "reading": token["reading"],
                    "partOfSpeech": token["partOfSpeech"],
                    "definition": token["definition"],
                    "startIndex": token["startIndex"],
                    "endIndex": token["endIndex"],
                }
                for token in analysis["tokens"]
            ],
        },
    )
    assert save_response.status_code == 201
    saved_text = save_response.json()

    library_response = await client.get("/api/v1/texts")
    assert library_response.status_code == 200
    assert len(library_response.json()["items"]) == 1

    saved_text_response = await client.get(f"/api/v1/texts/{saved_text['id']}")
    assert saved_text_response.status_code == 200
    assert saved_text_response.json()["title"] == "Flow text"

    flashcard_response = await client.post(
        "/api/v1/cards",
        json={
            "lemma": target_token["lemma"],
            "surface": target_token["surface"],
            "reading": target_token["lemmaReading"],
            "partOfSpeech": target_token["partOfSpeech"],
            "definition": target_token["definition"],
            "sourceTextId": saved_text["id"],
            "sourceTitle": saved_text["title"],
        },
    )
    assert flashcard_response.status_code == 201
    assert flashcard_response.json()["reading"] == "ヨム"

    flashcards_list_response = await client.get("/api/v1/cards")
    assert flashcards_list_response.status_code == 200
    flashcards = flashcards_list_response.json()["items"]
    assert len(flashcards) == 1

    due_response = await client.get("/api/v1/reviews/due")
    assert due_response.status_code == 200
    assert due_response.json()["dueCount"] == 1
    due_card = due_response.json()["items"][0]

    answer_response = await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": due_card["id"], "response": "good"},
    )
    assert answer_response.status_code == 200

    updated_due_response = await client.get("/api/v1/reviews/due")
    assert updated_due_response.status_code == 200
    assert updated_due_response.json()["dueCount"] == 0

    settings_response = await client.get("/api/v1/me/settings")
    assert settings_response.status_code == 200
    assert settings_response.json()["email"] == "flow@example.com"
