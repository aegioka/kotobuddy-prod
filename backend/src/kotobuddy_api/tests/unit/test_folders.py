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
from kotobuddy_api.db.models.saved_text import SavedText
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


def build_saved_text_payload() -> dict[str, object]:
    return {
        "title": "Norwegian Wood - Page 14",
        "text": "日本語を読みます。",
        "tokens": [
            {
                "surface": "日本語",
                "lemma": "日本語",
                "reading": "ニホンゴ",
                "partOfSpeech": "noun",
                "definition": "Japanese language",
                "startIndex": 0,
                "endIndex": 3,
            },
            {
                "surface": "を",
                "lemma": "を",
                "reading": None,
                "partOfSpeech": "particle",
                "definition": None,
                "startIndex": 3,
                "endIndex": 4,
            },
            {
                "surface": "読み",
                "lemma": "読む",
                "reading": "ヨミ",
                "partOfSpeech": "verb",
                "definition": "to read",
                "startIndex": 4,
                "endIndex": 6,
            },
            {
                "surface": "ます",
                "lemma": "ます",
                "reading": "マス",
                "partOfSpeech": "auxiliary",
                "definition": None,
                "startIndex": 6,
                "endIndex": 8,
            },
            {
                "surface": "。",
                "lemma": "。",
                "reading": None,
                "partOfSpeech": "punctuation",
                "definition": None,
                "startIndex": 8,
                "endIndex": 9,
            },
        ],
    }


async def create_folder(client: AsyncClient, name: str = "Norwegian Wood") -> dict[str, object]:
    response = await client.post("/api/v1/folders", json={"name": name})
    assert response.status_code == 201
    return response.json()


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


@pytest.mark.asyncio
async def test_delete_folder_can_preserve_contained_texts_as_unfoldered(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    folder = await create_folder(client, "Norwegian Wood")
    payload = build_saved_text_payload()
    payload["folderId"] = folder["id"]

    create_response = await client.post("/api/v1/texts", json=payload)
    assert create_response.status_code == 201
    saved_text_id = create_response.json()["id"]

    delete_response = await client.delete(f"/api/v1/folders/{folder['id']}?mode=preserve_texts")

    assert delete_response.status_code == 200
    payload = delete_response.json()
    assert payload["status"] == "deleted"
    assert payload["mode"] == "preserve_texts"
    assert payload["unfolderedTextCount"] == 1
    assert payload["deletedTextCount"] == 0

    folders_response = await client.get("/api/v1/folders")
    assert folders_response.status_code == 200
    assert folders_response.json()["items"] == []

    texts_response = await client.get("/api/v1/texts")
    assert texts_response.status_code == 200
    texts = texts_response.json()["items"]
    assert len(texts) == 1
    assert texts[0]["id"] == saved_text_id
    assert texts[0]["folderId"] is None
    assert texts[0]["folderName"] is None

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        saved_text = (
            await session.execute(select(SavedText).where(SavedText.id == saved_text_id))
        ).scalar_one()

    assert saved_text.folder_id is None


@pytest.mark.asyncio
async def test_delete_folder_can_remove_contained_texts_and_keep_flashcards(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    folder = await create_folder(client, "Norwegian Wood")
    payload = build_saved_text_payload()
    payload["folderId"] = folder["id"]

    create_response = await client.post("/api/v1/texts", json=payload)
    assert create_response.status_code == 201
    saved_text = create_response.json()

    flashcard_response = await client.post(
        "/api/v1/cards",
        json={
            "lemma": "読む",
            "surface": "読み",
            "reading": "ヨミ",
            "partOfSpeech": "verb",
            "definition": "to read",
            "sourceTextId": saved_text["id"],
            "sourceTitle": saved_text["title"],
        },
    )
    assert flashcard_response.status_code == 201

    delete_response = await client.delete(f"/api/v1/folders/{folder['id']}?mode=delete_texts")

    assert delete_response.status_code == 200
    payload = delete_response.json()
    assert payload["status"] == "deleted"
    assert payload["mode"] == "delete_texts"
    assert payload["unfolderedTextCount"] == 0
    assert payload["deletedTextCount"] == 1

    folders_response = await client.get("/api/v1/folders")
    assert folders_response.status_code == 200
    assert folders_response.json()["items"] == []

    texts_response = await client.get("/api/v1/texts")
    assert texts_response.status_code == 200
    assert texts_response.json()["items"] == []

    cards_response = await client.get("/api/v1/cards")
    assert cards_response.status_code == 200
    cards = cards_response.json()["items"]
    assert len(cards) == 1
    assert cards[0]["sourceTextId"] is None
    assert cards[0]["sourceTitle"] == saved_text["title"]

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        remaining_texts = (await session.execute(select(SavedText))).scalars().all()
        remaining_flashcards = (await session.execute(select(Flashcard))).scalars().all()

    assert remaining_texts == []
    assert len(remaining_flashcards) == 1
    assert remaining_flashcards[0].source_text_id is None


@pytest.mark.asyncio
async def test_delete_folder_rejects_foreign_owner(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    folder = await create_folder(client, "Norwegian Wood")
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    response = await client.delete(f"/api/v1/folders/{folder['id']}?mode=preserve_texts")

    assert response.status_code == 404
    assert response.json()["code"] == "folder_not_found"
