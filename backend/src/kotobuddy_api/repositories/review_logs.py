from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.review_log import ReviewLog


class ReviewLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        user_id: str,
        flashcard_id: str,
        response: str,
        previous_due_at: datetime | None,
        new_due_at: datetime,
        previous_interval_days: int,
        new_interval_days: int,
        previous_ease_factor: float,
        new_ease_factor: float,
    ) -> ReviewLog:
        review_log = ReviewLog(
            id=str(uuid4()),
            user_id=user_id,
            flashcard_id=flashcard_id,
            response=response,
            previous_due_at=previous_due_at,
            new_due_at=new_due_at,
            previous_interval_days=previous_interval_days,
            new_interval_days=new_interval_days,
            previous_ease_factor=previous_ease_factor,
            new_ease_factor=new_ease_factor,
        )
        self.session.add(review_log)
        await self.session.flush()
        return review_log

    async def delete_by_flashcard_id(self, *, flashcard_id: str, user_id: str) -> None:
        await self.session.execute(
            delete(ReviewLog).where(
                ReviewLog.flashcard_id == flashcard_id,
                ReviewLog.user_id == user_id,
            )
        )

    async def delete_by_user_id(self, *, user_id: str) -> None:
        await self.session.execute(delete(ReviewLog).where(ReviewLog.user_id == user_id))
