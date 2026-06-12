from __future__ import annotations

from uuid import uuid4

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from kotobuddy_api.db.models.flashcard import Flashcard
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

    async def delete_by_id_and_user_id(
        self,
        *,
        folder_id: str,
        user_id: str,
        delete_texts: bool,
    ) -> tuple[Folder, int] | None:
        folder = await self.get_by_id_and_user_id(folder_id=folder_id, user_id=user_id)
        if folder is None:
            return None

        text_count = await self.count_saved_texts_by_folder_id(folder_id=folder_id, user_id=user_id)

        if delete_texts:
            saved_text_ids = select(SavedText.id).where(
                SavedText.folder_id == folder_id,
                SavedText.user_id == user_id,
            )
            await self.session.execute(
                update(Flashcard)
                .where(
                    Flashcard.user_id == user_id,
                    Flashcard.source_text_id.in_(saved_text_ids),
                )
                .values(source_text_id=None)
            )
            result = await self.session.execute(
                select(SavedText)
                .options(selectinload(SavedText.tokens))
                .where(
                    SavedText.folder_id == folder_id,
                    SavedText.user_id == user_id,
                )
            )
            for saved_text in result.scalars().all():
                await self.session.delete(saved_text)
        else:
            await self.session.execute(
                update(SavedText)
                .where(
                    SavedText.folder_id == folder_id,
                    SavedText.user_id == user_id,
                )
                .values(folder_id=None)
            )

        await self.session.flush()
        await self.session.delete(folder)
        await self.session.flush()
        return folder, text_count

    async def count_saved_texts_by_folder_id(self, *, folder_id: str, user_id: str) -> int:
        result = await self.session.execute(
            select(func.count(SavedText.id)).where(
                SavedText.folder_id == folder_id,
                SavedText.user_id == user_id,
            )
        )
        return int(result.scalar_one())
