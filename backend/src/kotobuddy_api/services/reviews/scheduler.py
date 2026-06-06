from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from kotobuddy_api.db.models.flashcard import Flashcard

ReviewResponse = Literal["again", "hard", "good", "easy"]

MIN_EASE_FACTOR = 1.3
DEFAULT_EASE_FACTOR = 2.5


@dataclass(frozen=True, slots=True)
class ReviewScheduleUpdate:
    response: ReviewResponse
    reviewed_at: datetime
    previous_due_at: datetime | None
    new_due_at: datetime
    previous_interval_days: int
    new_interval_days: int
    previous_ease_factor: float
    new_ease_factor: float
    review_count: int
    lapses: int


def _normalize_interval_days(value: int) -> int:
    return max(0, value)


def _normalize_ease_factor(value: float | None) -> float:
    if value is None:
        return DEFAULT_EASE_FACTOR
    return max(MIN_EASE_FACTOR, round(value, 2))


def calculate_schedule_update(
    flashcard: Flashcard,
    *,
    response: ReviewResponse,
    now: datetime | None = None,
) -> ReviewScheduleUpdate:
    reviewed_at = now or datetime.now(UTC)
    previous_interval_days = _normalize_interval_days(flashcard.interval_days)
    previous_ease_factor = _normalize_ease_factor(flashcard.ease_factor)
    review_count = flashcard.review_count
    lapses = flashcard.lapses

    if response == "again":
        new_interval_days = 1
        new_ease_factor = max(MIN_EASE_FACTOR, round(previous_ease_factor - 0.2, 2))
        new_lapses = lapses + 1
    elif response == "hard":
        if review_count == 0:
            new_interval_days = 1
        else:
            new_interval_days = max(1, round(max(1, previous_interval_days) * 1.2))
        new_ease_factor = max(MIN_EASE_FACTOR, round(previous_ease_factor - 0.15, 2))
        new_lapses = lapses
    elif response == "good":
        if review_count == 0:
            new_interval_days = 1
        elif review_count == 1:
            new_interval_days = 3
        else:
            new_interval_days = max(1, round(max(1, previous_interval_days) * previous_ease_factor))
        new_ease_factor = previous_ease_factor
        new_lapses = lapses
    else:
        if review_count == 0:
            new_interval_days = 3
        elif review_count == 1:
            new_interval_days = 5
        else:
            new_interval_days = max(
                1,
                round(max(1, previous_interval_days) * previous_ease_factor * 1.3),
            )
        new_ease_factor = round(previous_ease_factor + 0.15, 2)
        new_lapses = lapses

    new_due_at = reviewed_at + timedelta(days=new_interval_days)
    return ReviewScheduleUpdate(
        response=response,
        reviewed_at=reviewed_at,
        previous_due_at=flashcard.due_at,
        new_due_at=new_due_at,
        previous_interval_days=previous_interval_days,
        new_interval_days=new_interval_days,
        previous_ease_factor=previous_ease_factor,
        new_ease_factor=new_ease_factor,
        review_count=review_count + 1,
        lapses=new_lapses,
    )
