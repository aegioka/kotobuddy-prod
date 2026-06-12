from __future__ import annotations

from uuid import uuid4

from datetime import UTC, datetime

from sqlalchemy import or_, select, update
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

    async def list_due_by_user_id(
        self,
        *,
        user_id: str,
        now: datetime | None = None,
    ) -> list[Flashcard]:
        effective_now = now or datetime.now(UTC)
        result = await self.session.execute(
            select(Flashcard)
            .where(
                Flashcard.user_id == user_id,
                or_(Flashcard.due_at.is_(None), Flashcard.due_at <= effective_now),
            )
            .order_by(Flashcard.due_at.asc().nullsfirst(), Flashcard.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_by_id_and_user_id(
        self,
        *,
        flashcard_id: str,
        user_id: str,
    ) -> Flashcard | None:
        result = await self.session.execute(
            select(Flashcard).where(
                Flashcard.id == flashcard_id,
                Flashcard.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def delete(self, flashcard: Flashcard) -> None:
        await self.session.delete(flashcard)
        await self.session.flush()

    async def delete_all_by_user_id(self, *, user_id: str) -> int:
        flashcards = await self.list_by_user_id(user_id=user_id)
        count = len(flashcards)
        for flashcard in flashcards:
            await self.session.delete(flashcard)
        await self.session.flush()
        return count

    async def clear_source_text_references(
        self,
        *,
        saved_text_id: str,
        user_id: str,
    ) -> None:
        await self.session.execute(
            update(Flashcard)
            .where(
                Flashcard.user_id == user_id,
                Flashcard.source_text_id == saved_text_id,
            )
            .values(source_text_id=None)
        )
