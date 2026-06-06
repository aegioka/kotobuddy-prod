from __future__ import annotations

from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from kotobuddy_api.db.models.folder import Folder
from kotobuddy_api.db.models.saved_text import SavedText
from kotobuddy_api.db.models.text_token import TextToken


class SavedTextRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        user_id: str,
        title: str,
        text: str,
        folder_id: str | None,
        tokens: list[dict[str, object]],
    ) -> SavedText:
        saved_text = SavedText(
            id=str(uuid4()),
            user_id=user_id,
            folder_id=folder_id,
            title=title,
            text=text,
        )
        saved_text.tokens = [
            TextToken(
                id=str(uuid4()),
                token_order=index,
                surface=token["surface"],
                lemma=token["lemma"],
                reading=token["reading"],
                part_of_speech=token["part_of_speech"],
                definition=token["definition"],
                start_index=token["start_index"],
                end_index=token["end_index"],
            )
            for index, token in enumerate(tokens, start=1)
        ]
        self.session.add(saved_text)
        await self.session.flush()
        return saved_text

    async def list_by_user_id(
        self,
        user_id: str,
        folder_id: str | None = None,
    ) -> list[tuple[SavedText, str | None, int]]:
        statement = (
            select(
                SavedText,
                Folder.name,
                func.count(TextToken.id).label("token_count"),
            )
            .outerjoin(Folder, Folder.id == SavedText.folder_id)
            .outerjoin(TextToken, TextToken.saved_text_id == SavedText.id)
            .where(SavedText.user_id == user_id)
            .group_by(SavedText.id, Folder.id)
            .order_by(SavedText.created_at.desc())
        )
        if folder_id:
            statement = statement.where(SavedText.folder_id == folder_id)

        result = await self.session.execute(statement)
        return [
            (saved_text, folder_name, int(token_count))
            for saved_text, folder_name, token_count in result.all()
        ]

    async def get_by_id_and_user_id(
        self,
        *,
        saved_text_id: str,
        user_id: str,
    ) -> tuple[SavedText, str | None] | None:
        result = await self.session.execute(
            select(SavedText, Folder.name)
            .outerjoin(Folder, Folder.id == SavedText.folder_id)
            .options(selectinload(SavedText.tokens))
            .where(
                SavedText.id == saved_text_id,
                SavedText.user_id == user_id,
            )
        )
        row = result.one_or_none()
        if row is None:
            return None

        saved_text, folder_name = row
        saved_text.tokens.sort(key=lambda token: token.token_order)
        return saved_text, folder_name

    async def delete_by_id_and_user_id(
        self,
        *,
        saved_text_id: str,
        user_id: str,
    ) -> SavedText | None:
        result = await self.session.execute(
            select(SavedText)
            .options(selectinload(SavedText.tokens))
            .where(
                SavedText.id == saved_text_id,
                SavedText.user_id == user_id,
            )
        )
        saved_text = result.scalar_one_or_none()
        if saved_text is None:
            return None

        await self.session.delete(saved_text)
        return saved_text

    async def get_title_by_id_and_user_id(
        self,
        *,
        saved_text_id: str,
        user_id: str,
    ) -> str | None:
        result = await self.session.execute(
            select(SavedText.title).where(
                SavedText.id == saved_text_id,
                SavedText.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()
