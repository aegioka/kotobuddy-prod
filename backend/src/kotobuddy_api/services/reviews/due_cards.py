from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from kotobuddy_api.repositories.flashcards import FlashcardRepository


@dataclass(frozen=True, slots=True)
class ReviewCardSnapshot:
    id: str
    lemma: str
    surface: str
    reading: str | None
    part_of_speech: str
    definition: str | None
    source_text_id: str | None
    source_title: str | None
    due_at: datetime | None
    last_reviewed_at: datetime | None
    interval_days: int
    ease_factor: float
    review_count: int
    lapses: int
    created_at: datetime


def snapshot_flashcard(flashcard) -> ReviewCardSnapshot:
    return ReviewCardSnapshot(
        id=flashcard.id,
        lemma=flashcard.lemma,
        surface=flashcard.surface,
        reading=flashcard.reading,
        part_of_speech=flashcard.part_of_speech,
        definition=flashcard.definition,
        source_text_id=flashcard.source_text_id,
        source_title=flashcard.source_title,
        due_at=flashcard.due_at,
        last_reviewed_at=flashcard.last_reviewed_at,
        interval_days=flashcard.interval_days,
        ease_factor=flashcard.ease_factor,
        review_count=flashcard.review_count,
        lapses=flashcard.lapses,
        created_at=flashcard.created_at,
    )


async def list_due_cards(
    repository: FlashcardRepository,
    *,
    user_id: str,
) -> list[ReviewCardSnapshot]:
    flashcards = await repository.list_due_by_user_id(user_id=user_id)
    return [snapshot_flashcard(flashcard) for flashcard in flashcards]
