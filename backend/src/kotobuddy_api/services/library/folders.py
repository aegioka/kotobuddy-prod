from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.folders import FolderRepository


@dataclass(slots=True)
class FolderSnapshot:
    id: str
    name: str
    created_at: datetime
    text_count: int


def validate_folder_name(name: str) -> str:
    normalized_name = name.strip()
    if not normalized_name:
        raise ApiError(
            code="invalid_folder_name",
            message="Folder name is required.",
            status_code=400,
        )

    return normalized_name


async def create_folder(
    repository: FolderRepository,
    *,
    user_id: str,
    name: str,
) -> FolderSnapshot:
    folder = await repository.create(
        user_id=user_id,
        name=validate_folder_name(name),
    )
    return FolderSnapshot(
        id=folder.id,
        name=folder.name,
        created_at=folder.created_at,
        text_count=0,
    )


async def list_folders(
    repository: FolderRepository,
    *,
    user_id: str,
) -> list[FolderSnapshot]:
    folders = await repository.list_by_user_id(user_id=user_id)
    return [
        FolderSnapshot(
            id=folder.id,
            name=folder.name,
            created_at=folder.created_at,
            text_count=text_count,
        )
        for folder, text_count in folders
    ]
