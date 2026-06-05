from sqlalchemy.ext.asyncio import AsyncSession


class SavedTextRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
