from sqlalchemy.ext.asyncio import AsyncSession


class DictionaryCacheRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
