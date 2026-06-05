from pydantic import BaseModel


class FolderSummary(BaseModel):
    id: str
    name: str
