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
async def test_billing_status_requires_authentication(client: AsyncClient) -> None:
    response = await client.get("/api/v1/billing/status")

    assert response.status_code == 401
    assert response.json()["code"] == "auth_required"


@pytest.mark.asyncio
async def test_billing_status_defaults_to_active_trial_after_registration(
    client: AsyncClient,
) -> None:
    await register_user(client)

    response = await client.get("/api/v1/billing/status")

    assert response.status_code == 200
    assert response.json() == {
        "status": "trialing",
        "currentPeriodEndsAt": response.json()["currentPeriodEndsAt"],
        "canStartTrial": False,
        "hasStripeCustomer": False,
        "isEntitled": True,
    }
    assert response.json()["currentPeriodEndsAt"] is not None


@pytest.mark.asyncio
async def test_reader_api_denies_authenticated_user_with_expired_entitlement(
    client: AsyncClient,
) -> None:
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
    assert response.json()["details"] == {
        "status": "expired",
        "can_start_trial": False,
    }


@pytest.mark.asyncio
async def test_registration_activates_entitlement_and_unlocks_reader(
    client: AsyncClient,
) -> None:
    await register_user(client)

    status_response = await client.get("/api/v1/billing/status")
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "trialing"
    assert status_response.json()["canStartTrial"] is False
    assert status_response.json()["hasStripeCustomer"] is False
    assert status_response.json()["isEntitled"] is True
    assert status_response.json()["currentPeriodEndsAt"] is not None

    reader_response = await client.post(
        "/api/v1/reader/analyze",
        json={"text": "日本語を読みます。"},
    )
    assert reader_response.status_code == 200
    payload = reader_response.json()
    assert payload["sessionId"]
    assert payload["text"] == "日本語を読みます。"
    assert payload["tokens"]


@pytest.mark.asyncio
async def test_expired_trial_remains_inactive_and_cannot_restart(client: AsyncClient) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.current_period_ends_at = datetime.now(UTC) - timedelta(minutes=1)
        await session.commit()

    status_response = await client.get("/api/v1/billing/status")
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "expired"
    assert status_response.json()["isEntitled"] is False
    assert status_response.json()["canStartTrial"] is False
    assert status_response.json()["hasStripeCustomer"] is False

    retry_response = await client.post("/api/v1/billing/trial/start")
    assert retry_response.status_code == 409
    assert retry_response.json()["code"] == "trial_already_used"


@pytest.mark.asyncio
async def test_start_trial_rejects_when_trial_is_already_active(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post("/api/v1/billing/trial/start")

    assert response.status_code == 409
    assert response.json()["code"] == "entitlement_already_active"


@pytest.mark.asyncio
async def test_cancel_trial_ends_access_immediately(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post("/api/v1/billing/cancel")

    assert response.status_code == 200
    assert response.json()["status"] == "canceled"
    assert response.json()["isEntitled"] is False
    assert response.json()["canStartTrial"] is False

    status_response = await client.get("/api/v1/billing/status")
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "canceled"
    assert status_response.json()["isEntitled"] is False


@pytest.mark.asyncio
async def test_cancel_requires_active_access(client: AsyncClient) -> None:
    response = await client.post("/api/v1/billing/cancel")

    assert response.status_code == 401
    assert response.json()["code"] == "auth_required"


@pytest.mark.asyncio
async def test_cancel_paid_subscription_requires_stripe_portal(client: AsyncClient) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.status = "active"
        subscription.stripe_customer_id = "cus_test_123"
        await session.commit()

    response = await client.post("/api/v1/billing/cancel")

    assert response.status_code == 409
    assert response.json()["code"] == "billing_portal_required"


@pytest.mark.asyncio
async def test_billing_status_is_not_rate_limited_during_normal_navigation(
    client: AsyncClient,
) -> None:
    await register_user(client)

    last_response = None
    for _ in range(20):
        last_response = await client.get("/api/v1/billing/status")

    assert last_response is not None
    assert last_response.status_code == 200
    assert last_response.json()["status"] == "trialing"
