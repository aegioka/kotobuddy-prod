from __future__ import annotations

from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.stripe_event import StripeEvent


class StripeEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, event_id: str) -> StripeEvent | None:
        return await self.session.get(StripeEvent, event_id)

    async def record_processed(
        self,
        *,
        event_id: str,
        event_type: str,
        processed_at: datetime,
    ) -> StripeEvent:
        stripe_event = StripeEvent(
            id=event_id,
            event_type=event_type,
            processed_at=processed_at,
        )
        self.session.add(stripe_event)
        await self.session.flush()
        return stripe_event
