from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.folders import FolderRepository
from kotobuddy_api.schemas.folders import CreateFolderRequest, FolderListResponse, FolderSummary
from kotobuddy_api.services.library.folders import (
    create_folder as create_folder_service,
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
