from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.services.flashcards.deduplication import (
    ensure_flashcard_not_exists,
    normalize_flashcard_lemma,
)


@dataclass(slots=True)
class FlashcardSnapshot:
    id: str
    lemma: str
    surface: str
    reading: str | None
    part_of_speech: str
    definition: str | None
    source_text_id: str | None
    source_title: str | None
    due_at: datetime | None
    created_at: datetime


def validate_flashcard_payload(*, lemma: str, surface: str, part_of_speech: str) -> None:
    if not lemma.strip() or not surface.strip() or not part_of_speech.strip():
        raise ApiError(
            code="invalid_flashcard_payload",
            message="A valid token is required to create a flashcard.",
            status_code=400,
        )


async def create_flashcard(
    repository: FlashcardRepository,
    *,
    user_id: str,
    lemma: str,
    surface: str,
    reading: str | None,
    part_of_speech: str,
    definition: str | None,
    source_text_id: str | None,
    source_title: str | None,
) -> FlashcardSnapshot:
    validate_flashcard_payload(
        lemma=lemma,
        surface=surface,
        part_of_speech=part_of_speech,
    )
    normalized_lemma = await ensure_flashcard_not_exists(
        repository,
        user_id=user_id,
        lemma=lemma,
    )
    flashcard = await repository.create(
        user_id=user_id,
        lemma=normalized_lemma,
        surface=surface.strip(),
        reading=reading,
        part_of_speech=part_of_speech.strip(),
        definition=definition.strip() if definition else None,
        source_text_id=source_text_id,
        source_title=source_title.strip() if source_title else None,
    )
    return FlashcardSnapshot(
        id=flashcard.id,
        lemma=normalize_flashcard_lemma(flashcard.lemma),
        surface=flashcard.surface,
        reading=flashcard.reading,
        part_of_speech=flashcard.part_of_speech,
        definition=flashcard.definition,
        source_text_id=flashcard.source_text_id,
        source_title=flashcard.source_title,
        due_at=flashcard.due_at,
        created_at=flashcard.created_at,
    )
