from __future__ import annotations

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.flashcard import Flashcard


class FlashcardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        user_id: str,
        lemma: str,
        surface: str,
        reading: str | None,
        part_of_speech: str,
        definition: str | None,
        source_text_id: str | None,
        source_title: str | None,
    ) -> Flashcard:
        flashcard = Flashcard(
            id=str(uuid4()),
            user_id=user_id,
            lemma=lemma,
            surface=surface,
            reading=reading,
            part_of_speech=part_of_speech,
            definition=definition,
            source_text_id=source_text_id,
            source_title=source_title,
        )
        self.session.add(flashcard)
        await self.session.flush()
        return flashcard

    async def get_by_lemma_and_user_id(self, *, lemma: str, user_id: str) -> Flashcard | None:
        result = await self.session.execute(
            select(Flashcard).where(
                Flashcard.user_id == user_id,
                Flashcard.lemma == lemma,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_user_id(self, *, user_id: str) -> list[Flashcard]:
        result = await self.session.execute(
            select(Flashcard)
            .where(Flashcard.user_id == user_id)
            .order_by(Flashcard.created_at.desc())
        )
        return list(result.scalars().all())
