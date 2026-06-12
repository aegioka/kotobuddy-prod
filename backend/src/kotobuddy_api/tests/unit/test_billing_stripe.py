from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.v1 import billing as billing_routes
from kotobuddy_api.db import models  # noqa: F401
from kotobuddy_api.db.base import Base
from kotobuddy_api.db.models.stripe_event import StripeEvent
from kotobuddy_api.db.models.subscription import Subscription
from kotobuddy_api.config.settings import Settings
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.services.billing import checkout as checkout_service
from kotobuddy_api.services.billing import customer_portal as customer_portal_service
from kotobuddy_api.integrations.stripe.client import StripeMissingCustomerError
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
async def test_checkout_endpoint_returns_hosted_url(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await register_user(client)

    async def fake_create_checkout_redirect(*_args, **_kwargs):
        return "https://checkout.stripe.test/session"

    monkeypatch.setattr(
        billing_routes,
        "create_checkout_redirect",
        fake_create_checkout_redirect,
    )

    response = await client.post("/api/v1/billing/checkout")

    assert response.status_code == 200
    assert response.json() == {"url": "https://checkout.stripe.test/session"}


@pytest.mark.asyncio
async def test_checkout_endpoint_remains_available_for_trialing_accounts(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.current_period_ends_at = datetime.now(UTC) + timedelta(days=365 * 5)
        await session.commit()

    async def fake_create_checkout_redirect(*_args, **_kwargs):
        return "https://checkout.stripe.test/trialing-session"

    monkeypatch.setattr(
        billing_routes,
        "create_checkout_redirect",
        fake_create_checkout_redirect,
    )

    response = await client.post("/api/v1/billing/checkout")

    assert response.status_code == 200
    assert response.json() == {"url": "https://checkout.stripe.test/trialing-session"}


@pytest.mark.asyncio
async def test_portal_endpoint_requires_linked_stripe_customer(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post("/api/v1/billing/portal")

    assert response.status_code == 409
    assert response.json()["code"] == "billing_portal_unavailable"


@pytest.mark.asyncio
async def test_portal_endpoint_returns_hosted_url(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.stripe_customer_id = "cus_123"
        await session.commit()

    async def fake_create_customer_portal_redirect(*_args, **_kwargs):
        return "https://billing.stripe.test/session"

    monkeypatch.setattr(
        billing_routes,
        "create_customer_portal_redirect",
        fake_create_customer_portal_redirect,
    )

    response = await client.post("/api/v1/billing/portal")

    assert response.status_code == 200
    assert response.json() == {"url": "https://billing.stripe.test/session"}


@pytest.mark.asyncio
async def test_checkout_service_recovers_from_stale_stripe_customer(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.stripe_customer_id = "cus_stale"
        subscription.stripe_subscription_id = "sub_stale"
        subscription.stripe_price_id = "price_stale"
        await session.commit()

    calls: list[str | None] = []

    def fake_create_checkout_session(**kwargs):
        calls.append(kwargs["customer_id"])
        if kwargs["customer_id"] == "cus_stale":
            raise StripeMissingCustomerError("missing customer")

        class FakeCheckoutSession:
            url = "https://checkout.stripe.test/recovered-session"

        return FakeCheckoutSession()

    monkeypatch.setattr(
        checkout_service,
        "create_checkout_session",
        fake_create_checkout_session,
    )

    async with session_factory() as session:
        url = await checkout_service.create_checkout_redirect(
            UserRepository(session),
            SubscriptionRepository(session),
            user_id=(await session.execute(select(Subscription))).scalar_one().user_id,
            settings=Settings(
                frontend_url="https://www.kotobuddy.com",
                stripe_secret_key="sk_test_123",
                stripe_price_id="price_test_123",
            ),
        )
        await session.commit()

    assert url == "https://checkout.stripe.test/recovered-session"
    assert calls == ["cus_stale", None]

    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()

    assert subscription.stripe_customer_id is None
    assert subscription.stripe_subscription_id is None
    assert subscription.stripe_price_id is None


@pytest.mark.asyncio
async def test_portal_service_clears_stale_stripe_customer(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await register_user(client)

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        subscription.stripe_customer_id = "cus_stale"
        subscription.stripe_subscription_id = "sub_stale"
        subscription.stripe_price_id = "price_stale"
        await session.commit()

    def fake_create_portal_session(**_kwargs):
        raise StripeMissingCustomerError("missing customer")

    monkeypatch.setattr(
        customer_portal_service,
        "create_billing_portal_session",
        fake_create_portal_session,
    )

    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        with pytest.raises(customer_portal_service.ApiError) as exc_info:
            await customer_portal_service.create_customer_portal_redirect(
                SubscriptionRepository(session),
                user_id=subscription.user_id,
                settings=Settings(
                    frontend_url="https://www.kotobuddy.com",
                    stripe_secret_key="sk_test_123",
                ),
            )
        await session.commit()

    assert exc_info.value.code == "billing_portal_unavailable"

    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()

    assert subscription.stripe_customer_id is None
    assert subscription.stripe_subscription_id is None
    assert subscription.stripe_price_id is None


@pytest.mark.asyncio
async def test_stripe_webhook_rejects_invalid_signature(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_construct_stripe_event(**_kwargs):
        raise billing_routes.StripeIntegrationError("bad signature")

    monkeypatch.setattr(
        billing_routes,
        "construct_stripe_event",
        fake_construct_stripe_event,
    )

    response = await client.post(
        "/api/v1/billing/webhooks/stripe",
        content=b"{}",
        headers={"Stripe-Signature": "invalid"},
    )

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_webhook_signature"


@pytest.mark.asyncio
async def test_stripe_webhook_is_not_rate_limited_by_user_billing_bucket(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_construct_stripe_event(**_kwargs):
        raise billing_routes.StripeIntegrationError("bad signature")

    monkeypatch.setattr(
        billing_routes,
        "construct_stripe_event",
        fake_construct_stripe_event,
    )

    last_response = None
    for _ in range(15):
        last_response = await client.post(
            "/api/v1/billing/webhooks/stripe",
            content=b"{}",
            headers={"Stripe-Signature": "invalid"},
        )

    assert last_response is not None
    assert last_response.status_code == 400
    assert last_response.json()["code"] == "invalid_webhook_signature"


@pytest.mark.asyncio
async def test_stripe_webhook_reconciles_subscription_idempotently(client: AsyncClient) -> None:
    await register_user(client)

    fake_event = {
        "id": "evt_test_1",
        "type": "customer.subscription.updated",
        "data": {
            "object": {
                "id": "sub_test_1",
                "customer": "cus_test_1",
                "status": "active",
                "current_period_end": int(
                    (datetime.now(UTC) + timedelta(days=30)).timestamp()
                ),
                "metadata": {"user_id": None},
                "items": {"data": [{"price": {"id": "price_test_1"}}]},
            }
        },
    }

    session_factory = app.state.test_session_factory
    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        fake_event["data"]["object"]["metadata"]["user_id"] = subscription.user_id

    def fake_construct_stripe_event(**_kwargs):
        return fake_event

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(
        billing_routes,
        "construct_stripe_event",
        fake_construct_stripe_event,
    )

    try:
        first_response = await client.post(
            "/api/v1/billing/webhooks/stripe",
            content=b"{}",
            headers={"Stripe-Signature": "good"},
        )
        second_response = await client.post(
            "/api/v1/billing/webhooks/stripe",
            content=b"{}",
            headers={"Stripe-Signature": "good"},
        )
    finally:
        monkeypatch.undo()

    assert first_response.status_code == 200
    assert first_response.json() == {"processed": True}
    assert second_response.status_code == 200
    assert second_response.json() == {"processed": False}

    async with session_factory() as session:
        subscription = (await session.execute(select(Subscription))).scalar_one()
        events = (await session.execute(select(StripeEvent))).scalars().all()

    assert subscription.status == "active"
    assert subscription.stripe_customer_id == "cus_test_1"
    assert subscription.stripe_subscription_id == "sub_test_1"
    assert subscription.stripe_price_id == "price_test_1"
    assert len(events) == 1
