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
from kotobuddy_api.db.models.flashcard import Flashcard
from kotobuddy_api.db.models.review_log import ReviewLog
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


async def register_and_entitle_user(client: AsyncClient, email: str) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "very-secret-pass",
            "displayName": "Reviewer",
        },
    )
    assert response.status_code == 201

    trial_response = await client.post("/api/v1/billing/trial/start")
    assert trial_response.status_code == 201


async def create_flashcard(
    client: AsyncClient,
    *,
    lemma: str = "読む",
    surface: str = "読みます",
    source_title: str = "Norwegian Wood - Page 14",
) -> dict[str, object]:
    response = await client.post(
        "/api/v1/cards",
        json={
            "lemma": lemma,
            "surface": surface,
            "reading": "ヨミマス",
            "partOfSpeech": "verb",
            "definition": "to read",
            "sourceTitle": source_title,
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.mark.asyncio
async def test_due_queue_returns_due_cards_for_current_user_only(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader-one@example.com")
    await create_flashcard(client, lemma="読む", surface="読みます")
    user_one_second_card = await create_flashcard(client, lemma="飲む", surface="飲みます")
    await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": user_one_second_card["id"], "response": "good"},
    )
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "reader-two@example.com")
    user_two_card = await create_flashcard(client, lemma="書く", surface="書きます")

    response = await client.get("/api/v1/reviews/due")

    assert response.status_code == 200
    payload = response.json()
    assert payload["dueCount"] == 1
    assert [item["id"] for item in payload["items"]] == [user_two_card["id"]]


@pytest.mark.asyncio
async def test_review_answer_updates_schedule_and_writes_history(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    flashcard = await create_flashcard(client)

    response = await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": flashcard["id"], "response": "easy"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["flashcard"]["id"] == flashcard["id"]
    assert payload["flashcard"]["reviewCount"] == 1
    assert payload["flashcard"]["intervalDays"] == 3
    assert payload["flashcard"]["easeFactor"] == 2.65
    assert payload["flashcard"]["lapses"] == 0
    assert payload["flashcard"]["dueAt"] is not None
    assert payload["reviewedAt"] is not None

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        stored_flashcard = await session.get(Flashcard, flashcard["id"])
        logs = (
            await session.execute(
                select(ReviewLog).where(ReviewLog.flashcard_id == flashcard["id"])
            )
        ).scalars().all()

    assert stored_flashcard is not None
    assert stored_flashcard.review_count == 1
    assert stored_flashcard.interval_days == 3
    assert stored_flashcard.ease_factor == 2.65
    assert stored_flashcard.due_at is not None
    assert len(logs) == 1
    assert logs[0].response == "easy"
    assert logs[0].previous_interval_days == 0
    assert logs[0].new_interval_days == 3


@pytest.mark.asyncio
async def test_review_answer_rejects_flashcards_owned_by_other_users(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader-one@example.com")
    flashcard = await create_flashcard(client)
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "reader-two@example.com")

    response = await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": flashcard["id"], "response": "again"},
    )

    assert response.status_code == 404
    assert response.json()["code"] == "flashcard_not_found"


@pytest.mark.asyncio
async def test_due_queue_omits_cards_not_yet_due(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    flashcard = await create_flashcard(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        stored_flashcard = await session.get(Flashcard, flashcard["id"])
        assert stored_flashcard is not None
        stored_flashcard.due_at = datetime.now(UTC) + timedelta(days=2)
        stored_flashcard.interval_days = 2
        await session.commit()

    response = await client.get("/api/v1/reviews/due")

    assert response.status_code == 200
    assert response.json() == {"dueCount": 0, "items": []}
