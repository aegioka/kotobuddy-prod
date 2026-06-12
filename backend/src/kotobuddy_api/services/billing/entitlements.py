from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from starlette import status

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.db.models.subscription import Subscription
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.services.auth.sessions import normalize_utc_datetime

SubscriptionStatus = Literal[
    "inactive",
    "trialing",
    "active",
    "past_due",
    "canceled",
    "expired",
]

ACTIVE_ENTITLEMENT_STATUSES = {"trialing", "active"}
TRIAL_DAYS = 7


@dataclass(frozen=True, slots=True)
class BillingSnapshot:
    status: SubscriptionStatus
    current_period_ends_at: datetime | None
    can_start_trial: bool
    has_stripe_customer: bool
    is_entitled: bool


def _status_is_expired(
    subscription: Subscription | None,
    *,
    now: datetime,
) -> bool:
    if subscription is None or subscription.current_period_ends_at is None:
        return False

    if subscription.status not in ACTIVE_ENTITLEMENT_STATUSES:
        return False

    return normalize_utc_datetime(subscription.current_period_ends_at) <= now


def snapshot_subscription(subscription: Subscription | None) -> BillingSnapshot:
    now = datetime.now(UTC)
    if subscription is None:
        return BillingSnapshot(
            status="inactive",
            current_period_ends_at=None,
            can_start_trial=True,
            has_stripe_customer=False,
            is_entitled=False,
        )

    effective_status: SubscriptionStatus = subscription.status  # type: ignore[assignment]
    if _status_is_expired(subscription, now=now):
        effective_status = "expired"

    return BillingSnapshot(
        status=effective_status,
        current_period_ends_at=(
            normalize_utc_datetime(subscription.current_period_ends_at)
            if subscription.current_period_ends_at
            else None
        ),
        can_start_trial=subscription.trial_started_at is None,
        has_stripe_customer=subscription.stripe_customer_id is not None,
        is_entitled=effective_status in ACTIVE_ENTITLEMENT_STATUSES,
    )


async def get_billing_snapshot(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
) -> BillingSnapshot:
    subscription = await subscription_repository.get_by_user_id(user_id)
    return snapshot_subscription(subscription)


async def ensure_initial_billing_state(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
) -> BillingSnapshot:
    existing_subscription = await subscription_repository.get_by_user_id(user_id)
    if existing_subscription is not None:
        return snapshot_subscription(existing_subscription)

    return await start_trial(subscription_repository, user_id=user_id)


async def require_entitlement(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
) -> BillingSnapshot:
    snapshot = await get_billing_snapshot(subscription_repository, user_id=user_id)
    if snapshot.is_entitled:
        return snapshot

    raise ApiError(
        code="entitlement_required",
        message="Start your trial or resume an active subscription to continue.",
        status_code=status.HTTP_403_FORBIDDEN,
        details={"status": snapshot.status, "can_start_trial": snapshot.can_start_trial},
    )


async def start_trial(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
) -> BillingSnapshot:
    current_subscription = await subscription_repository.get_by_user_id(user_id)
    current_snapshot = snapshot_subscription(current_subscription)

    if current_snapshot.is_entitled:
        raise ApiError(
            code="entitlement_already_active",
            message="Your account already has active access.",
            status_code=status.HTTP_409_CONFLICT,
        )

    if not current_snapshot.can_start_trial:
        raise ApiError(
            code="trial_already_used",
            message="This account has already used its trial.",
            status_code=status.HTTP_409_CONFLICT,
        )

    now = datetime.now(UTC)
    trial_ends_at = now + timedelta(days=TRIAL_DAYS)
    if current_subscription is None:
        current_subscription = await subscription_repository.create_for_user(
            user_id=user_id,
            status="trialing",
            trial_started_at=now,
            current_period_ends_at=trial_ends_at,
        )
    else:
        current_subscription.status = "trialing"
        current_subscription.trial_started_at = now
        current_subscription.current_period_ends_at = trial_ends_at
        await subscription_repository.session.flush()

    return snapshot_subscription(current_subscription)


async def cancel_access(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
) -> BillingSnapshot:
    current_subscription = await subscription_repository.get_by_user_id(user_id)
    current_snapshot = snapshot_subscription(current_subscription)

    if current_subscription is None or not current_snapshot.is_entitled:
        raise ApiError(
            code="no_active_access",
            message="There is no active trial or subscription to cancel.",
            status_code=status.HTTP_409_CONFLICT,
        )

    if current_subscription.stripe_customer_id:
        raise ApiError(
            code="billing_portal_required",
            message="Use the Stripe billing portal to cancel this subscription.",
            status_code=status.HTTP_409_CONFLICT,
        )

    current_subscription.status = "canceled"
    current_subscription.current_period_ends_at = datetime.now(UTC)
    await subscription_repository.session.flush()
    return snapshot_subscription(current_subscription)
