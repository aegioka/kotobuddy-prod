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


class SavedTextTokenResponse(TextSchemaModel):
    id: str
    surface: str
    lemma: str
    reading: str | None = None
    lemma_reading: str | None = None
    part_of_speech: str
    definition: str | None = None
    start_index: int
    end_index: int


class SavedTextDetailResponse(TextSchemaModel):
    id: str
    title: str
    text: str
    created_at: datetime
    folder_id: str | None
    folder_name: str | None
    tokens: list[SavedTextTokenResponse]


class DeleteSavedTextResponse(TextSchemaModel):
    status: str = "deleted"
    id: str
    folder_id: str | None
