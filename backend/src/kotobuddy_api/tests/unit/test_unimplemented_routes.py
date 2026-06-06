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
    trial_response = await client.post("/api/v1/billing/trial/start")
    assert trial_response.status_code == 201


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("path", "message"),
    [
        ("/api/v1/cards", "Flashcard listing is not implemented yet."),
        ("/api/v1/texts", "Saved text listing is not implemented yet."),
        ("/api/v1/folders", "Folder listing is not implemented yet."),
        ("/api/v1/reviews/due", "Review queues are not implemented yet."),
    ],
)
async def test_scaffolded_protected_routes_return_normalized_not_implemented(
    client: AsyncClient,
    path: str,
    message: str,
) -> None:
    await register_user(client)

    response = await client.get(path)

    assert response.status_code == 501
    assert response.json() == {
        "code": "feature_not_implemented",
        "message": message,
        "details": None,
    }
