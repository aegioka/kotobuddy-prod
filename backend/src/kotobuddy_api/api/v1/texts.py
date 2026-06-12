from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.repositories.folders import FolderRepository
from kotobuddy_api.repositories.saved_texts import SavedTextRepository
from kotobuddy_api.schemas.texts import (
    CreateSavedTextRequest,
    DeleteSavedTextResponse,
    SavedTextDetailResponse,
    SavedTextListResponse,
    SavedTextSummary,
    SavedTextTokenResponse,
)
from kotobuddy_api.services.library.saved_texts import (
    delete_saved_text,
    get_saved_text_detail,
    list_saved_texts,
    resolve_folder_assignment,
    save_analyzed_text,
)

router = APIRouter()


@router.get("", response_model=SavedTextListResponse)
async def list_texts(
    user_id: str = Depends(require_authenticated_user_id),
    folder_id: str | None = Query(default=None, alias="folderId"),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> SavedTextListResponse:
    scoped_folder_id = None
    if folder_id:
        scoped_folder_id, _folder_name = await resolve_folder_assignment(
            FolderRepository(session),
            user_id=user_id,
            folder_id=folder_id,
            new_folder_name=None,
        )

    snapshots = await list_saved_texts(
        SavedTextRepository(session),
        user_id=user_id,
        folder_id=scoped_folder_id,
    )
    return SavedTextListResponse(
        items=[
            SavedTextSummary(
                id=snapshot.id,
                title=snapshot.title,
                created_at=snapshot.created_at,
                folder_id=snapshot.folder_id,
                folder_name=snapshot.folder_name,
                token_count=snapshot.token_count,
            )
            for snapshot in snapshots
        ]
    )


@router.post("", response_model=SavedTextSummary, status_code=status.HTTP_201_CREATED)
async def create_text(
    payload: CreateSavedTextRequest,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> SavedTextSummary:
    folder_id, folder_name = await resolve_folder_assignment(
        FolderRepository(session),
        user_id=user_id,
        folder_id=payload.folder_id,
        new_folder_name=payload.new_folder_name,
    )

    snapshot = await save_analyzed_text(
        SavedTextRepository(session),
        user_id=user_id,
        title=payload.title,
        text=payload.text,
        folder_id=folder_id,
        tokens=[token.model_dump() for token in payload.tokens],
    )
    await session.commit()
    return SavedTextSummary(
        id=snapshot.id,
        title=snapshot.title,
        created_at=snapshot.created_at,
        folder_id=snapshot.folder_id,
        folder_name=folder_name,
        token_count=snapshot.token_count,
    )


@router.get("/{text_id}", response_model=SavedTextDetailResponse)
async def get_text(
    text_id: str,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> SavedTextDetailResponse:
    snapshot = await get_saved_text_detail(
        SavedTextRepository(session),
        user_id=user_id,
        saved_text_id=text_id,
    )
    return SavedTextDetailResponse(
        id=snapshot.id,
        title=snapshot.title,
        text=snapshot.text,
        created_at=snapshot.created_at,
        folder_id=snapshot.folder_id,
        folder_name=snapshot.folder_name,
        tokens=[
            SavedTextTokenResponse(
                id=token.id,
                surface=token.surface,
                lemma=token.lemma,
                reading=token.reading,
                lemma_reading=token.lemma_reading,
                part_of_speech=token.part_of_speech,
                definition=token.definition,
                start_index=token.start_index,
                end_index=token.end_index,
            )
            for token in snapshot.tokens
        ],
    )


@router.delete("/{text_id}", response_model=DeleteSavedTextResponse)
async def delete_text(
    text_id: str,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> DeleteSavedTextResponse:
    await FlashcardRepository(session).clear_source_text_references(
        saved_text_id=text_id,
        user_id=user_id,
    )
    snapshot = await delete_saved_text(
        SavedTextRepository(session),
        user_id=user_id,
        saved_text_id=text_id,
    )
    await session.commit()
    return DeleteSavedTextResponse(
        id=snapshot.id,
        folder_id=snapshot.folder_id,
    )
