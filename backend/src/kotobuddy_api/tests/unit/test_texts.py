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
async def test_create_saved_text_persists_user_owned_analysis(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")

    response = await client.post("/api/v1/texts", json=build_saved_text_payload())

    assert response.status_code == 201
    payload = response.json()
    assert payload["title"] == "Norwegian Wood - Page 14"
    assert payload["tokenCount"] == 5
    assert payload["id"]

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        saved_text = (
            await session.execute(
                select(SavedText).where(SavedText.id == payload["id"])
            )
        ).scalar_one()

    assert saved_text.user_id
    assert saved_text.title == "Norwegian Wood - Page 14"
    assert saved_text.text == "日本語を読みます。"


@pytest.mark.asyncio
async def test_create_saved_text_rejects_unanalyzed_payload(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    payload = build_saved_text_payload()
    payload["tokens"] = [
        {
            "surface": "違う",
            "lemma": "違う",
            "reading": "チガウ",
            "partOfSpeech": "verb",
            "definition": "to differ",
            "startIndex": 0,
            "endIndex": 2,
        }
    ]

    response = await client.post("/api/v1/texts", json=payload)

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_saved_text_payload"


@pytest.mark.asyncio
async def test_saved_text_list_only_returns_authenticated_users_texts(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    await client.post("/api/v1/texts", json=build_saved_text_payload())
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    response = await client.get("/api/v1/texts")

    assert response.status_code == 200
    assert response.json()["items"] == []


@pytest.mark.asyncio
async def test_create_saved_text_can_assign_existing_folder(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    folder = await create_folder(client)
    payload = build_saved_text_payload()
    payload["folderId"] = folder["id"]

    response = await client.post("/api/v1/texts", json=payload)

    assert response.status_code == 201
    saved_text = response.json()
    assert saved_text["folderId"] == folder["id"]

    list_response = await client.get("/api/v1/texts")
    assert list_response.status_code == 200
    assert list_response.json()["items"][0]["folderName"] == "Norwegian Wood"


@pytest.mark.asyncio
async def test_create_saved_text_can_create_new_folder_inline(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    payload = build_saved_text_payload()
    payload["newFolderName"] = "Kafka on the Shore"

    response = await client.post("/api/v1/texts", json=payload)

    assert response.status_code == 201
    saved_text = response.json()
    assert saved_text["folderId"]
    assert saved_text["folderName"] == "Kafka on the Shore"

    folders_response = await client.get("/api/v1/folders")
    assert folders_response.status_code == 200
    assert folders_response.json()["items"][0]["name"] == "Kafka on the Shore"


@pytest.mark.asyncio
async def test_get_saved_text_detail_returns_owned_analysis_snapshot(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/texts", json=build_saved_text_payload())
    saved_text_id = create_response.json()["id"]

    response = await client.get(f"/api/v1/texts/{saved_text_id}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == saved_text_id
    assert payload["text"] == "日本語を読みます。"
    assert payload["tokens"]
    assert payload["tokens"][0]["surface"] == "日本語"
    assert payload["tokens"][2]["lemmaReading"] == "ヨム"


@pytest.mark.asyncio
async def test_get_saved_text_detail_rejects_foreign_saved_text_lookup(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/texts", json=build_saved_text_payload())
    saved_text_id = create_response.json()["id"]
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    response = await client.get(f"/api/v1/texts/{saved_text_id}")

    assert response.status_code == 404
    assert response.json()["code"] == "saved_text_not_found"


@pytest.mark.asyncio
async def test_list_saved_texts_can_filter_by_folder(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    first_folder = await create_folder(client, "Norwegian Wood")
    second_folder = await create_folder(client, "Kafka on the Shore")

    first_payload = build_saved_text_payload()
    first_payload["folderId"] = first_folder["id"]
    second_payload = build_saved_text_payload()
    second_payload["title"] = "Kafka on the Shore - Page 8"
    second_payload["folderId"] = second_folder["id"]

    await client.post("/api/v1/texts", json=first_payload)
    await client.post("/api/v1/texts", json=second_payload)

    response = await client.get(f"/api/v1/texts?folderId={first_folder['id']}")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["folderId"] == first_folder["id"]
    assert items[0]["title"] == "Norwegian Wood - Page 14"


@pytest.mark.asyncio
async def test_delete_saved_text_removes_text_but_preserves_folder(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    folder = await create_folder(client, "Norwegian Wood")
    payload = build_saved_text_payload()
    payload["folderId"] = folder["id"]
    create_response = await client.post("/api/v1/texts", json=payload)
    saved_text_id = create_response.json()["id"]

    delete_response = await client.delete(f"/api/v1/texts/{saved_text_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["status"] == "deleted"
    assert delete_response.json()["folderId"] == folder["id"]

    texts_response = await client.get("/api/v1/texts")
    assert texts_response.status_code == 200
    assert texts_response.json()["items"] == []

    folders_response = await client.get("/api/v1/folders")
    assert folders_response.status_code == 200
    assert folders_response.json()["items"][0]["id"] == folder["id"]
    assert folders_response.json()["items"][0]["textCount"] == 0


@pytest.mark.asyncio
async def test_delete_saved_text_rejects_foreign_owner(client: AsyncClient) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/texts", json=build_saved_text_payload())
    saved_text_id = create_response.json()["id"]
    await client.post("/api/v1/auth/logout")

    await register_and_entitle_user(client, "other@example.com")

    delete_response = await client.delete(f"/api/v1/texts/{saved_text_id}")

    assert delete_response.status_code == 404
    assert delete_response.json()["code"] == "saved_text_not_found"


@pytest.mark.asyncio
async def test_delete_saved_text_clears_flashcard_source_reference_but_keeps_flashcard(
    client: AsyncClient,
) -> None:
    await register_and_entitle_user(client, "reader@example.com")
    create_response = await client.post("/api/v1/texts", json=build_saved_text_payload())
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

    delete_response = await client.delete(f"/api/v1/texts/{saved_text['id']}")

    assert delete_response.status_code == 200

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
