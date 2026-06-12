from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class AnalyzedToken:
    id: str
    surface: str
    lemma: str
    reading: str | None
    lemma_reading: str | None
    part_of_speech: str
    definition: str | None
    start_index: int
    end_index: int


@dataclass(slots=True)
class AnalyzedText:
    session_id: str
    text: str
    tokens: list[AnalyzedToken]


class LanguageEngine:
    language_code: str

    async def analyze_text(self, text: str) -> AnalyzedText:
        raise NotImplementedError
