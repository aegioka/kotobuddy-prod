from sqlalchemy.ext.asyncio import AsyncSession


class FlashcardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
