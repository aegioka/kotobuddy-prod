from __future__ import annotations

from datetime import UTC, datetime

from kotobuddy_api.db.models.subscription import Subscription
from kotobuddy_api.integrations.stripe.mappers import (
    StripeSubscriptionUpdate,
    map_checkout_session_completed,
    map_subscription_event,
)
from kotobuddy_api.repositories.stripe_events import StripeEventRepository
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository


async def _get_target_subscription(
    subscription_repository: SubscriptionRepository,
    *,
    update: StripeSubscriptionUpdate,
) -> Subscription | None:
    if update.stripe_subscription_id:
        subscription = await subscription_repository.get_by_stripe_subscription_id(
            update.stripe_subscription_id
        )
        if subscription is not None:
            return subscription

    if update.stripe_customer_id:
        subscription = await subscription_repository.get_by_stripe_customer_id(
            update.stripe_customer_id
        )
        if subscription is not None:
            return subscription

    if update.user_id:
        return await subscription_repository.get_by_user_id(update.user_id)

    return None


async def _apply_subscription_update(
    subscription_repository: SubscriptionRepository,
    *,
    update: StripeSubscriptionUpdate,
) -> None:
    subscription = await _get_target_subscription(subscription_repository, update=update)
    if subscription is None:
        return

    subscription.status = update.status
    subscription.current_period_ends_at = update.current_period_ends_at
    if update.stripe_customer_id:
        subscription.stripe_customer_id = update.stripe_customer_id
    if update.stripe_subscription_id:
        subscription.stripe_subscription_id = update.stripe_subscription_id
    if update.stripe_price_id:
        subscription.stripe_price_id = update.stripe_price_id
    await subscription_repository.session.flush()


async def process_stripe_event(
    stripe_event_repository: StripeEventRepository,
    subscription_repository: SubscriptionRepository,
    *,
    event,
) -> bool:
    if await stripe_event_repository.get_by_id(event["id"]) is not None:
        return False

    event_type = event["type"]
    if event_type == "checkout.session.completed":
        update = map_checkout_session_completed(event)
        if update is not None:
            await _apply_subscription_update(subscription_repository, update=update)
    elif event_type in {"customer.subscription.updated", "customer.subscription.deleted"}:
        update = map_subscription_event(event)
        await _apply_subscription_update(subscription_repository, update=update)
    else:
        return False

    await stripe_event_repository.record_processed(
        event_id=event["id"],
        event_type=event_type,
        processed_at=datetime.now(UTC),
    )
    return True


def build_webhook_success_response(processed: bool) -> dict[str, bool]:
    return {"processed": processed}
