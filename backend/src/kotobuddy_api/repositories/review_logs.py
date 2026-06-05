from sqlalchemy.ext.asyncio import AsyncSession


class ReviewLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
