from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class TextSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class SavedTextTokenPayload(TextSchemaModel):
    surface: str = Field(min_length=1, max_length=255)
    lemma: str = Field(min_length=1, max_length=255)
    reading: str | None = Field(default=None, max_length=255)
    part_of_speech: str = Field(min_length=1, max_length=255)
    definition: str | None = None
    start_index: int = Field(ge=0)
    end_index: int = Field(gt=0)


class CreateSavedTextRequest(TextSchemaModel):
    title: str = Field(min_length=1, max_length=160)
    text: str = Field(min_length=1, max_length=20000)
    folder_id: str | None = None
    new_folder_name: str | None = Field(default=None, max_length=120)
    tokens: list[SavedTextTokenPayload] = Field(min_length=1)


class SavedTextSummary(TextSchemaModel):
    id: str
    title: str
    created_at: datetime
    folder_id: str | None
    folder_name: str | None
    token_count: int


class SavedTextListResponse(TextSchemaModel):
    items: list[SavedTextSummary]
