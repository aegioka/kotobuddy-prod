from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class FolderSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class CreateFolderRequest(FolderSchemaModel):
    name: str = Field(min_length=1, max_length=120)


class FolderSummary(FolderSchemaModel):
    id: str
    name: str
    created_at: datetime
    text_count: int


class FolderListResponse(FolderSchemaModel):
    items: list[FolderSummary]


DeleteFolderMode = Literal["preserve_texts", "delete_texts"]


class DeleteFolderResponse(FolderSchemaModel):
    status: str = "deleted"
    id: str
    mode: DeleteFolderMode
    unfoldered_text_count: int
    deleted_text_count: int
