from __future__ import annotations

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.flashcards import FlashcardRepository


def normalize_flashcard_lemma(lemma: str) -> str:
    return lemma.strip()


async def ensure_flashcard_not_exists(
    repository: FlashcardRepository,
    *,
    user_id: str,
    lemma: str,
) -> str:
    normalized_lemma = normalize_flashcard_lemma(lemma)
    existing = await repository.get_by_lemma_and_user_id(
        lemma=normalized_lemma,
        user_id=user_id,
    )
    if existing is not None:
        raise ApiError(
            code="flashcard_exists",
            message="This word is already in your study list.",
            status_code=409,
        )

    return normalized_lemma
