from __future__ import annotations


PART_OF_SPEECH_LABELS = {
    "名詞": "noun",
    "動詞": "verb",
    "形容詞": "i-adjective",
    "形容動詞": "na-adjective",
    "副詞": "adverb",
    "連体詞": "pre-noun adjectival",
    "接続詞": "conjunction",
    "感動詞": "interjection",
    "助詞": "particle",
    "助動詞": "auxiliary",
    "記号": "symbol",
}


def normalize_lemma(raw_lemma: str | None, surface: str) -> str:
    if not raw_lemma or raw_lemma == "*":
        return surface

    return raw_lemma


def normalize_reading(raw_reading: str | None) -> str | None:
    if not raw_reading or raw_reading == "*":
        return None

    return raw_reading


def format_part_of_speech(primary: str | None, secondary: str | None) -> str:
    normalized_primary = primary or "unknown"
    primary_label = PART_OF_SPEECH_LABELS.get(normalized_primary, normalized_primary.lower())

    if not secondary or secondary == "*":
        return primary_label

    return f"{primary_label} · {secondary.lower()}"
