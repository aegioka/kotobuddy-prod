from __future__ import annotations

from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.folder import Folder
from kotobuddy_api.db.models.saved_text import SavedText


class FolderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, user_id: str, name: str) -> Folder:
        folder = Folder(
            id=str(uuid4()),
            user_id=user_id,
            name=name,
        )
        self.session.add(folder)
        await self.session.flush()
        return folder

    async def get_by_id_and_user_id(self, *, folder_id: str, user_id: str) -> Folder | None:
        result = await self.session.execute(
            select(Folder).where(
                Folder.id == folder_id,
                Folder.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_user_id(self, *, user_id: str) -> list[tuple[Folder, int]]:
        result = await self.session.execute(
            select(
                Folder,
                func.count(SavedText.id).label("text_count"),
            )
            .outerjoin(SavedText, SavedText.folder_id == Folder.id)
            .where(Folder.user_id == user_id)
            .group_by(Folder.id)
            .order_by(Folder.name.asc())
        )
        return [(folder, int(text_count)) for folder, text_count in result.all()]
