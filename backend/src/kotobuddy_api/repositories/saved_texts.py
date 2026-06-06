from __future__ import annotations

from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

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
        tokens: list[dict[str, object]],
    ) -> SavedText:
        saved_text = SavedText(
            id=str(uuid4()),
            user_id=user_id,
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

    async def list_by_user_id(self, user_id: str) -> list[tuple[SavedText, int]]:
        result = await self.session.execute(
            select(
                SavedText,
                func.count(TextToken.id).label("token_count"),
            )
            .outerjoin(TextToken, TextToken.saved_text_id == SavedText.id)
            .where(SavedText.user_id == user_id)
            .group_by(SavedText.id)
            .order_by(SavedText.created_at.desc())
        )
        return [(saved_text, int(token_count)) for saved_text, token_count in result.all()]
