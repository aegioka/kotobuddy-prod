from pydantic import BaseModel


class SavedTextSummary(BaseModel):
    id: str
    title: str
    folder_id: str | None = None
