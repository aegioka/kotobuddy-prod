from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import ipadic
from fugashi import GenericTagger

from kotobuddy_api.services.language_engine.japanese.normalization import (
    format_part_of_speech,
    normalize_lemma,
    normalize_reading,
)


@dataclass(slots=True)
class ParsedJapaneseToken:
    surface: str
    lemma: str
    reading: str | None
    part_of_speech: str
    start_index: int
    end_index: int


@lru_cache(maxsize=1)
def get_tagger() -> GenericTagger:
    return GenericTagger(ipadic.MECAB_ARGS)


def tokenize_japanese_text(text: str) -> list[ParsedJapaneseToken]:
    tokens: list[ParsedJapaneseToken] = []
    search_from = 0

    for word in get_tagger()(text):
        feature = word.feature
        primary_part = feature[0] if len(feature) > 0 else None
        secondary_part = feature[1] if len(feature) > 1 else None
        start_index = text.find(word.surface, search_from)

        if start_index == -1:
            start_index = search_from

        end_index = start_index + len(word.surface)
        search_from = end_index

        if primary_part == "記号":
            continue

        lemma = normalize_lemma(feature[6] if len(feature) > 6 else None, word.surface)
        reading = normalize_reading(feature[7] if len(feature) > 7 else None)
        part_of_speech = format_part_of_speech(primary_part, secondary_part)

        tokens.append(
            ParsedJapaneseToken(
                surface=word.surface,
                lemma=lemma,
                reading=reading,
                part_of_speech=part_of_speech,
                start_index=start_index,
                end_index=end_index,
            )
        )

    return tokens
