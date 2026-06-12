from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.folders import FolderRepository
from kotobuddy_api.schemas.folders import (
    CreateFolderRequest,
    DeleteFolderMode,
    DeleteFolderResponse,
    FolderListResponse,
    FolderSummary,
)
from kotobuddy_api.services.library.folders import (
    create_folder as create_folder_service,
    delete_folder as delete_folder_service,
    list_folders as list_folders_service,
)

router = APIRouter()


@router.get("", response_model=FolderListResponse)
async def list_folders(
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> FolderListResponse:
    snapshots = await list_folders_service(
        FolderRepository(session),
        user_id=user_id,
    )
    return FolderListResponse(
        items=[
            FolderSummary(
                id=snapshot.id,
                name=snapshot.name,
                created_at=snapshot.created_at,
                text_count=snapshot.text_count,
            )
            for snapshot in snapshots
        ]
    )


@router.post("", response_model=FolderSummary, status_code=status.HTTP_201_CREATED)
async def create_folder_route(
    payload: CreateFolderRequest,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> FolderSummary:
    snapshot = await create_folder_service(
        FolderRepository(session),
        user_id=user_id,
        name=payload.name,
    )
    await session.commit()
    return FolderSummary(
        id=snapshot.id,
        name=snapshot.name,
        created_at=snapshot.created_at,
        text_count=snapshot.text_count,
    )


@router.delete("/{folder_id}", response_model=DeleteFolderResponse)
async def delete_folder_route(
    folder_id: str,
    mode: DeleteFolderMode = Query(default="preserve_texts"),
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> DeleteFolderResponse:
    snapshot = await delete_folder_service(
        FolderRepository(session),
        user_id=user_id,
        folder_id=folder_id,
        mode=mode,
    )
    await session.commit()
    return DeleteFolderResponse(
        id=snapshot.id,
        mode=snapshot.mode,
        unfoldered_text_count=snapshot.unfoldered_text_count,
        deleted_text_count=snapshot.deleted_text_count,
    )
