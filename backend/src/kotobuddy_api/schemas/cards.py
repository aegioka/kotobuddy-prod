from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class CardSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class CreateFlashcardRequest(CardSchemaModel):
    lemma: str = Field(min_length=1, max_length=255)
    surface: str = Field(min_length=1, max_length=255)
    reading: str | None = Field(default=None, max_length=255)
    part_of_speech: str = Field(min_length=1, max_length=255)
    definition: str | None = None
    source_text_id: str | None = None
    source_title: str | None = Field(default=None, max_length=160)


class FlashcardSummary(CardSchemaModel):
    id: str
    lemma: str
    surface: str
    reading: str | None = None
    part_of_speech: str
    definition: str | None = None
    source_text_id: str | None = None
    source_title: str | None = None
    due_at: datetime | None = None
    created_at: datetime


class FlashcardListResponse(CardSchemaModel):
    items: list[FlashcardSummary]


class DeleteFlashcardResponse(CardSchemaModel):
    status: str = "deleted"
    id: str


class DeleteAllFlashcardsResponse(CardSchemaModel):
    status: str = "deleted_all"
    count: int
