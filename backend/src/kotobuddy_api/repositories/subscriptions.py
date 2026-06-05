from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.subscription import Subscription


class SubscriptionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_user_id(self, user_id: str) -> Subscription | None:
        result = await self.session.execute(
            select(Subscription).where(Subscription.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_stripe_customer_id(self, stripe_customer_id: str) -> Subscription | None:
        result = await self.session.execute(
            select(Subscription).where(Subscription.stripe_customer_id == stripe_customer_id)
        )
        return result.scalar_one_or_none()

    async def get_by_stripe_subscription_id(
        self,
        stripe_subscription_id: str,
    ) -> Subscription | None:
        result = await self.session.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_subscription_id
            )
        )
        return result.scalar_one_or_none()

    async def create_for_user(
        self,
        *,
        user_id: str,
        status: str,
        trial_started_at: datetime | None,
        current_period_ends_at: datetime | None,
    ) -> Subscription:
        subscription = Subscription(
            id=str(uuid4()),
            user_id=user_id,
            status=status,
            stripe_customer_id=None,
            stripe_subscription_id=None,
            stripe_price_id=None,
            trial_started_at=trial_started_at,
            current_period_ends_at=current_period_ends_at,
        )
        self.session.add(subscription)
        await self.session.flush()
        return subscription

    async def update_status(
        self,
        subscription: Subscription,
        *,
        status: str,
        current_period_ends_at: datetime | None,
    ) -> Subscription:
        subscription.status = status
        subscription.current_period_ends_at = current_period_ends_at
        await self.session.flush()
        return subscription

    async def update_stripe_fields(
        self,
        subscription: Subscription,
        *,
        stripe_customer_id: str | None,
        stripe_subscription_id: str | None,
        stripe_price_id: str | None,
    ) -> Subscription:
        subscription.stripe_customer_id = stripe_customer_id
        subscription.stripe_subscription_id = stripe_subscription_id
        subscription.stripe_price_id = stripe_price_id
        await self.session.flush()
        return subscription
