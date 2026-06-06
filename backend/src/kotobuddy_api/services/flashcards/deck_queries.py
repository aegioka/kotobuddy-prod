from __future__ import annotations

from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.services.flashcards.create import FlashcardSnapshot


async def list_flashcards(
    repository: FlashcardRepository,
    *,
    user_id: str,
) -> list[FlashcardSnapshot]:
    flashcards = await repository.list_by_user_id(user_id=user_id)
    return [
        FlashcardSnapshot(
            id=flashcard.id,
            lemma=flashcard.lemma,
            surface=flashcard.surface,
            reading=flashcard.reading,
            part_of_speech=flashcard.part_of_speech,
            definition=flashcard.definition,
            source_text_id=flashcard.source_text_id,
            source_title=flashcard.source_title,
            due_at=flashcard.due_at,
            created_at=flashcard.created_at,
        )
        for flashcard in flashcards
    ]
