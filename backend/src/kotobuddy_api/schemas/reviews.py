from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class ReviewSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class ReviewCardSummary(ReviewSchemaModel):
    id: str
    lemma: str
    surface: str
    reading: str | None = None
    part_of_speech: str
    definition: str | None = None
    source_text_id: str | None = None
    source_title: str | None = None
    due_at: datetime | None = None
    last_reviewed_at: datetime | None = None
    interval_days: int
    ease_factor: float
    review_count: int
    lapses: int
    created_at: datetime


class ReviewQueueResponse(ReviewSchemaModel):
    due_count: int
    items: list[ReviewCardSummary]


class SubmitReviewAnswerRequest(ReviewSchemaModel):
    flashcard_id: str = Field(min_length=1)
    response: Literal["again", "hard", "good", "easy"]


class SubmitReviewAnswerResponse(ReviewSchemaModel):
    flashcard: ReviewCardSummary
    reviewed_at: datetime
