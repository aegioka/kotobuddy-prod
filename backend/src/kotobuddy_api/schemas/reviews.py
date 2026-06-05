from pydantic import BaseModel


class ReviewQueueSummary(BaseModel):
    due_count: int
