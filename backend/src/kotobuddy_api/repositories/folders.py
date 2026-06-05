from sqlalchemy.ext.asyncio import AsyncSession


class FolderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
