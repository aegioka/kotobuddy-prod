from pydantic import BaseModel, ConfigDict, Field

MAX_READER_CHARACTERS = 5000


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class ReaderSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class AnalyzeTextRequest(ReaderSchemaModel):
    text: str = Field(min_length=1, max_length=MAX_READER_CHARACTERS)


class ReaderTokenResponse(ReaderSchemaModel):
    id: str
    surface: str
    lemma: str
    reading: str | None = None
    lemma_reading: str | None = None
    part_of_speech: str
    definition: str | None = None
    start_index: int
    end_index: int


class AnalyzeTextResponse(ReaderSchemaModel):
    session_id: str
    text: str
    tokens: list[ReaderTokenResponse]
