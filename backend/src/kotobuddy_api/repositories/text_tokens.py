from sqlalchemy.ext.asyncio import AsyncSession


class TextTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
