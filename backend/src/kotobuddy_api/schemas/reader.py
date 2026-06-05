from pydantic import BaseModel, Field


class AnalyzeTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


class ReaderTokenResponse(BaseModel):
    id: str
    surface: str
    lemma: str
    reading: str | None = None
    part_of_speech: str
    definition: str | None = None


class AnalyzeTextResponse(BaseModel):
    session_id: str
    text: str
    tokens: list[ReaderTokenResponse]
