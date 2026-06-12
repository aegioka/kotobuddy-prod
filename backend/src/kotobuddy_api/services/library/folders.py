from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.folders import FolderRepository


@dataclass(slots=True)
class FolderSnapshot:
    id: str
    name: str
    created_at: datetime
    text_count: int


DeleteFolderMode = Literal["preserve_texts", "delete_texts"]


@dataclass(slots=True)
class DeletedFolderSnapshot:
    id: str
    mode: DeleteFolderMode
    unfoldered_text_count: int
    deleted_text_count: int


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


async def delete_folder(
    repository: FolderRepository,
    *,
    user_id: str,
    folder_id: str,
    mode: DeleteFolderMode,
) -> DeletedFolderSnapshot:
    deleted_folder = await repository.delete_by_id_and_user_id(
        folder_id=folder_id,
        user_id=user_id,
        delete_texts=mode == "delete_texts",
    )
    if deleted_folder is None:
        raise ApiError(
            code="folder_not_found",
            message="The requested folder could not be found.",
            status_code=404,
        )

    folder, text_count = deleted_folder
    return DeletedFolderSnapshot(
        id=folder.id,
        mode=mode,
        unfoldered_text_count=text_count if mode == "preserve_texts" else 0,
        deleted_text_count=text_count if mode == "delete_texts" else 0,
    )
