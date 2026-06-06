from __future__ import annotations

import unicodedata


SEPARATOR_SURFACES = {
    " ",
    "\n",
    "\r",
    "\t",
    "　",
    "。",
    "、",
    "！",
    "？",
    "「",
    "」",
    "（",
    "）",
    "(",
    ")",
    "『",
    "』",
    "・",
    "…",
    "—",
    "―",
    "〜",
    "～",
    "：",
    ":",
    "；",
    ";",
    "，",
    ",",
    "．",
    ".",
}


def classify_character(value: str) -> str:
    if value in SEPARATOR_SURFACES:
        return "separator"

    name = unicodedata.name(value, "")
    if "CJK UNIFIED IDEOGRAPH" in name:
        return "kanji"
    if "HIRAGANA" in name:
        return "hiragana"
    if "KATAKANA" in name or value == "ー":
        return "katakana"
    if value.isascii() and value.isalnum():
        return "latin"

    return "other"


def tokenize_japanese_text(text: str) -> list[str]:
    tokens: list[str] = []
    current = ""
    current_kind: str | None = None

    for character in text:
        kind = classify_character(character)
        if kind == "separator":
            if current:
                tokens.append(current)
                current = ""
                current_kind = None
            continue

        if current and kind != current_kind:
            tokens.append(current)
            current = character
            current_kind = kind
            continue

        current += character
        current_kind = kind

    if current:
        tokens.append(current)

    return tokens
