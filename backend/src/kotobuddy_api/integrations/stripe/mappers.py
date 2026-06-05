from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal


MappedSubscriptionStatus = Literal["trialing", "active", "past_due", "canceled", "expired"]


@dataclass(frozen=True, slots=True)
class StripeSubscriptionUpdate:
    user_id: str | None
    stripe_customer_id: str | None
    stripe_subscription_id: str | None
    stripe_price_id: str | None
    status: MappedSubscriptionStatus
    current_period_ends_at: datetime | None


def stripe_timestamp_to_datetime(value: int | None) -> datetime | None:
    if value is None:
        return None

    return datetime.fromtimestamp(value, tz=UTC)


def map_stripe_status(status: str | None) -> MappedSubscriptionStatus:
    if status == "trialing":
        return "trialing"
    if status == "active":
        return "active"
    if status == "past_due":
        return "past_due"
    if status == "canceled":
        return "canceled"

    return "expired"


def map_checkout_session_completed(event: Any) -> StripeSubscriptionUpdate | None:
    data = event["data"]["object"]
    metadata = data.get("metadata") or {}
    stripe_subscription_id = data.get("subscription")
    stripe_customer_id = data.get("customer")

    if not stripe_subscription_id or not stripe_customer_id:
        return None

    return StripeSubscriptionUpdate(
        user_id=metadata.get("user_id") or data.get("client_reference_id"),
        stripe_customer_id=stripe_customer_id,
        stripe_subscription_id=stripe_subscription_id,
        stripe_price_id=None,
        status="active",
        current_period_ends_at=None,
    )


def map_subscription_event(event: Any) -> StripeSubscriptionUpdate:
    data = event["data"]["object"]
    items = ((data.get("items") or {}).get("data") or [])
    first_item = items[0] if items else {}
    price = first_item.get("price") or {}
    metadata = data.get("metadata") or {}

    return StripeSubscriptionUpdate(
        user_id=metadata.get("user_id"),
        stripe_customer_id=data.get("customer"),
        stripe_subscription_id=data.get("id"),
        stripe_price_id=price.get("id"),
        status=map_stripe_status(data.get("status")),
        current_period_ends_at=stripe_timestamp_to_datetime(data.get("current_period_end")),
    )
