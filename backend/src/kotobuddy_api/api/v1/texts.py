from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.folders import FolderRepository
from kotobuddy_api.repositories.saved_texts import SavedTextRepository
from kotobuddy_api.schemas.texts import CreateSavedTextRequest, SavedTextListResponse, SavedTextSummary
from kotobuddy_api.services.library.saved_texts import (
    list_saved_texts,
    resolve_folder_assignment,
    save_analyzed_text,
)

router = APIRouter()


@router.get("", response_model=SavedTextListResponse)
async def list_texts(
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> SavedTextListResponse:
    snapshots = await list_saved_texts(SavedTextRepository(session), user_id=user_id)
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
