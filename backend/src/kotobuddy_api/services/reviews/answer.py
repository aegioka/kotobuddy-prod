from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.repositories.review_logs import ReviewLogRepository
from kotobuddy_api.services.reviews.due_cards import ReviewCardSnapshot, snapshot_flashcard
from kotobuddy_api.services.reviews.scheduler import ReviewResponse, calculate_schedule_update


@dataclass(frozen=True, slots=True)
class ReviewAnswerSnapshot:
    flashcard: ReviewCardSnapshot
    reviewed_at: datetime


async def submit_review_answer(
    flashcard_repository: FlashcardRepository,
    review_log_repository: ReviewLogRepository,
    *,
    user_id: str,
    flashcard_id: str,
    response: ReviewResponse,
) -> ReviewAnswerSnapshot:
    flashcard = await flashcard_repository.get_by_id_and_user_id(
        flashcard_id=flashcard_id,
        user_id=user_id,
    )
    if flashcard is None:
        raise ApiError(
            code="flashcard_not_found",
            message="This flashcard could not be found.",
            status_code=404,
        )

    schedule_update = calculate_schedule_update(flashcard, response=response)
    flashcard.due_at = schedule_update.new_due_at
    flashcard.last_reviewed_at = schedule_update.reviewed_at
    flashcard.interval_days = schedule_update.new_interval_days
    flashcard.ease_factor = schedule_update.new_ease_factor
    flashcard.review_count = schedule_update.review_count
    flashcard.lapses = schedule_update.lapses

    await review_log_repository.create(
        user_id=user_id,
        flashcard_id=flashcard.id,
        response=response,
        previous_due_at=schedule_update.previous_due_at,
        new_due_at=schedule_update.new_due_at,
        previous_interval_days=schedule_update.previous_interval_days,
        new_interval_days=schedule_update.new_interval_days,
        previous_ease_factor=schedule_update.previous_ease_factor,
        new_ease_factor=schedule_update.new_ease_factor,
    )
    await flashcard_repository.session.flush()

    return ReviewAnswerSnapshot(
        flashcard=snapshot_flashcard(flashcard),
        reviewed_at=schedule_update.reviewed_at,
    )
