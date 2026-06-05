from pydantic import BaseModel


class FlashcardSummary(BaseModel):
    id: str
    lemma: str
    reading: str | None = None
    due_at: str | None = None
