from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.password_reset_token import PasswordResetToken


class PasswordResetTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_token(
        self,
        *,
        user_id: str,
        token_hash: str,
        expires_at: datetime,
    ) -> PasswordResetToken:
        token = PasswordResetToken(
            id=str(uuid4()),
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def get_by_id_and_hash(
        self,
        *,
        token_id: str,
        token_hash: str,
    ) -> PasswordResetToken | None:
        result = await self.session.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.id == token_id,
                PasswordResetToken.token_hash == token_hash,
            )
        )
        return result.scalar_one_or_none()

    async def mark_used(
        self,
        token: PasswordResetToken,
        *,
        used_at: datetime,
    ) -> None:
        token.used_at = used_at
        await self.session.flush()
