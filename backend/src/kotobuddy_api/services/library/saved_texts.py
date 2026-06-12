from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.folders import FolderRepository
from kotobuddy_api.repositories.saved_texts import SavedTextRepository
from kotobuddy_api.services.language_engine.japanese.tokenizer import resolve_lemma_reading
from kotobuddy_api.services.library.folders import create_folder, validate_folder_name


@dataclass(slots=True)
class SavedTextSnapshot:
    id: str
    title: str
    text: str
    created_at: datetime
    folder_id: str | None
    folder_name: str | None
    token_count: int


@dataclass(slots=True)
class SavedTextTokenSnapshot:
    id: str
    surface: str
    lemma: str
    reading: str | None
    lemma_reading: str | None
    part_of_speech: str
    definition: str | None
    start_index: int
    end_index: int


@dataclass(slots=True)
class SavedTextDetailSnapshot:
    id: str
    title: str
    text: str
    created_at: datetime
    folder_id: str | None
    folder_name: str | None
    tokens: list[SavedTextTokenSnapshot]


@dataclass(slots=True)
class DeletedSavedTextSnapshot:
    id: str
    folder_id: str | None


def validate_saved_text_payload(
    *,
    title: str,
    text: str,
    tokens: list[dict[str, object]],
) -> None:
    if not title.strip():
        raise ApiError(
            code="invalid_saved_text_payload",
            message="Saved text title is required.",
            status_code=400,
        )

    if not text.strip() or not tokens:
        raise ApiError(
            code="invalid_saved_text_payload",
            message="Only analyzed text can be saved.",
            status_code=400,
        )

    text_length = len(text)
    for token in tokens:
        start_index = int(token["start_index"])
        end_index = int(token["end_index"])
        surface = str(token["surface"])
        if start_index < 0 or end_index > text_length or start_index >= end_index:
            raise ApiError(
                code="invalid_saved_text_payload",
                message="Only analyzed text can be saved.",
                status_code=400,
            )
        if text[start_index:end_index] != surface:
            raise ApiError(
                code="invalid_saved_text_payload",
                message="Only analyzed text can be saved.",
                status_code=400,
            )


async def save_analyzed_text(
    repository: SavedTextRepository,
    *,
    user_id: str,
    title: str,
    text: str,
    folder_id: str | None,
    tokens: list[dict[str, object]],
) -> SavedTextSnapshot:
    validate_saved_text_payload(title=title, text=text, tokens=tokens)
    saved_text = await repository.create(
        user_id=user_id,
        title=title.strip(),
        text=text,
        folder_id=folder_id,
        tokens=tokens,
    )
    return SavedTextSnapshot(
        id=saved_text.id,
        title=saved_text.title,
        text=saved_text.text,
        created_at=saved_text.created_at,
        folder_id=saved_text.folder_id,
        folder_name=None,
        token_count=len(tokens),
    )


async def list_saved_texts(
    repository: SavedTextRepository,
    *,
    user_id: str,
    folder_id: str | None = None,
) -> list[SavedTextSnapshot]:
    saved_texts = await repository.list_by_user_id(user_id, folder_id=folder_id)
    return [
        SavedTextSnapshot(
            id=saved_text.id,
            title=saved_text.title,
            text=saved_text.text,
            created_at=saved_text.created_at,
            folder_id=saved_text.folder_id,
            folder_name=folder_name,
            token_count=token_count,
        )
        for saved_text, folder_name, token_count in saved_texts
    ]


async def get_saved_text_detail(
    repository: SavedTextRepository,
    *,
    user_id: str,
    saved_text_id: str,
) -> SavedTextDetailSnapshot:
    row = await repository.get_by_id_and_user_id(saved_text_id=saved_text_id, user_id=user_id)
    if row is None:
        raise ApiError(
            code="saved_text_not_found",
            message="The requested saved text could not be found.",
            status_code=404,
        )

    saved_text, folder_name = row
    return SavedTextDetailSnapshot(
        id=saved_text.id,
        title=saved_text.title,
        text=saved_text.text,
        created_at=saved_text.created_at,
        folder_id=saved_text.folder_id,
        folder_name=folder_name,
        tokens=[
            SavedTextTokenSnapshot(
                id=token.id,
                surface=token.surface,
                lemma=token.lemma,
                reading=token.reading,
                lemma_reading=resolve_lemma_reading(token.lemma, token.reading),
                part_of_speech=token.part_of_speech,
                definition=token.definition,
                start_index=token.start_index,
                end_index=token.end_index,
            )
            for token in saved_text.tokens
        ],
    )


async def delete_saved_text(
    repository: SavedTextRepository,
    *,
    user_id: str,
    saved_text_id: str,
) -> DeletedSavedTextSnapshot:
    saved_text = await repository.delete_by_id_and_user_id(
        saved_text_id=saved_text_id,
        user_id=user_id,
    )
    if saved_text is None:
        raise ApiError(
            code="saved_text_not_found",
            message="The requested saved text could not be found.",
            status_code=404,
        )

    return DeletedSavedTextSnapshot(
        id=saved_text.id,
        folder_id=saved_text.folder_id,
    )


async def require_owned_folder_id(
    repository: FolderRepository,
    *,
    user_id: str,
    folder_id: str,
) -> str:
    folder = await repository.get_by_id_and_user_id(folder_id=folder_id, user_id=user_id)
    if folder is None:
        raise ApiError(
            code="folder_not_found",
            message="The selected folder could not be found.",
            status_code=404,
        )

    return folder.id


async def resolve_folder_assignment(
    repository: FolderRepository,
    *,
    user_id: str,
    folder_id: str | None,
    new_folder_name: str | None,
) -> tuple[str | None, str | None]:
    if folder_id and new_folder_name and new_folder_name.strip():
        raise ApiError(
            code="invalid_folder_assignment",
            message="Choose an existing folder or create a new one, not both.",
            status_code=400,
        )

    if new_folder_name and new_folder_name.strip():
        folder = await create_folder(
            repository,
            user_id=user_id,
            name=validate_folder_name(new_folder_name),
        )
        return folder.id, folder.name

    if folder_id:
        owned_folder_id = await require_owned_folder_id(
            repository,
            user_id=user_id,
            folder_id=folder_id,
        )
        folder = await repository.get_by_id_and_user_id(folder_id=owned_folder_id, user_id=user_id)
        assert folder is not None
        return folder.id, folder.name

    return None, None
