from __future__ import annotations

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
            "displayName": "Reader",
        },
    )
    assert response.status_code == 201


def build_flashcard_payload() -> dict[str, object]:
    return {
        "lemma": "する",
        "surface": "します",
        "reading": "シマス",
        "partOfSpeech": "verb",
        "definition": "to do",
        "sourceTitle": "Norwegian Wood - Page 14",
    }


@pytest.mark.asyncio
async def test_create_flashcard_persists_token_fields(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")

    response = await client.post("/api/v1/cards", json=build_flashcard_payload())

    assert response.status_code == 201
    payload = response.json()
    assert payload["lemma"] == "する"
    assert payload["surface"] == "します"
    assert payload["reading"] == "スル"
    assert payload["sourceTitle"] == "Norwegian Wood - Page 14"


@pytest.mark.asyncio
async def test_create_flashcard_rejects_duplicate_lemma_for_same_user(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    await client.post("/api/v1/cards", json=build_flashcard_payload())

    duplicate_response = await client.post("/api/v1/cards", json=build_flashcard_payload())

    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["code"] == "flashcard_exists"


@pytest.mark.asyncio
async def test_list_flashcards_is_scoped_to_current_user(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    await client.post("/api/v1/cards", json=build_flashcard_payload())
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    response = await client.get("/api/v1/cards")

    assert response.status_code == 200
    assert response.json()["items"] == []


@pytest.mark.asyncio
async def test_delete_flashcard_removes_record_from_storage(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/cards", json=build_flashcard_payload())
    flashcard_id = create_response.json()["id"]

    delete_response = await client.delete(f"/api/v1/cards/{flashcard_id}")

    assert delete_response.status_code == 200
    assert delete_response.json() == {"status": "deleted", "id": flashcard_id}

    list_response = await client.get("/api/v1/cards")
    assert list_response.status_code == 200
    assert list_response.json()["items"] == []

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        remaining = (await session.execute(select(Flashcard))).scalars().all()
    assert remaining == []


@pytest.mark.asyncio
async def test_delete_flashcard_removes_associated_review_logs(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/cards", json=build_flashcard_payload())
    flashcard_id = create_response.json()["id"]

    answer_response = await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": flashcard_id, "response": "good"},
    )
    assert answer_response.status_code == 200

    delete_response = await client.delete(f"/api/v1/cards/{flashcard_id}")

    assert delete_response.status_code == 200

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        remaining_logs = (await session.execute(select(ReviewLog))).scalars().all()
        remaining_flashcards = (await session.execute(select(Flashcard))).scalars().all()

    assert remaining_logs == []
    assert remaining_flashcards == []


@pytest.mark.asyncio
async def test_delete_flashcard_rejects_missing_card(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")

    response = await client.delete("/api/v1/cards/missing-card")

    assert response.status_code == 404
    assert response.json()["code"] == "flashcard_not_found"


@pytest.mark.asyncio
async def test_delete_all_flashcards_removes_only_current_user_records(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    await client.post("/api/v1/cards", json=build_flashcard_payload())
    second_payload = build_flashcard_payload() | {"lemma": "行く", "surface": "行きます", "reading": "イキマス"}
    await client.post("/api/v1/cards", json=second_payload)
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")
    await client.post("/api/v1/cards", json=build_flashcard_payload())
    delete_response = await client.delete("/api/v1/cards")

    assert delete_response.status_code == 200
    assert delete_response.json() == {"status": "deleted_all", "count": 1}

    list_response = await client.get("/api/v1/cards")
    assert list_response.status_code == 200
    assert list_response.json()["items"] == []

    await client.post("/api/v1/auth/logout")
    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "reader@example.com", "password": "very-secret-pass"},
    )
    assert login_response.status_code == 200
    reader_list_response = await client.get("/api/v1/cards")

    assert reader_list_response.status_code == 200
    assert len(reader_list_response.json()["items"]) == 2


@pytest.mark.asyncio
async def test_delete_all_flashcards_clears_review_logs_for_current_user(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/cards", json=build_flashcard_payload())
    flashcard_id = create_response.json()["id"]
    answer_response = await client.post(
        "/api/v1/reviews/answer",
        json={"flashcardId": flashcard_id, "response": "good"},
    )
    assert answer_response.status_code == 200

    delete_response = await client.delete("/api/v1/cards")

    assert delete_response.status_code == 200
    assert delete_response.json() == {"status": "deleted_all", "count": 1}

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        remaining_logs = (await session.execute(select(ReviewLog))).scalars().all()
        remaining_flashcards = (await session.execute(select(Flashcard))).scalars().all()

    assert remaining_logs == []
    assert remaining_flashcards == []
