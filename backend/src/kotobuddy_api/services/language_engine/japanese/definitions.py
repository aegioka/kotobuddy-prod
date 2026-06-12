from __future__ import annotations

from jamdict.jmdict import JMDEntry

from kotobuddy_api.services.language_engine.japanese.dictionary import lookup_entry


GRAMMAR_PART_OF_SPEECH_PREFIXES = ("particle", "auxiliary", "conjunction")

GRAMMAR_DEFINITION_OVERRIDES = {
    "で": "at; in; by; with; using; because of",
    "に": "at; in; on; to; toward; for; into",
    "と": "if; when; and; with; quoting particle",
    "も": "also; too; even",
    "は": "topic marker; as for",
    "が": "subject marker; but",
    "を": "direct object marker; through",
    "へ": "to; toward",
    "の": "of; 's; nominalizer",
    "から": "from; because",
    "まで": "until; up to",
    "より": "than; from; more than",
    "や": "and such as; among others",
    "か": "question marker; or",
    "て": "te-form linker; and; by doing",
    "た": "past/perfect auxiliary",
    "ない": "negative auxiliary; not",
    "ます": "polite auxiliary",
    "たり": "such actions as ...; doing things like ...",
    "し": "and; plus; because",
    "でも": "but; however; even; even if",
    "だけ": "only; just",
    "しか": "only; nothing but (with negative)",
    "ほど": "to the extent that; about; approximately",
    "ながら": "while; although",
    "ので": "because; since",
    "のに": "although; despite; in order to",
    "ために": "for; in order to; because of",
    "ように": "so that; in order to; like",
    "について": "about; regarding",
    "によって": "by; depending on; according to",
    "として": "as; in the role of",
    "としては": "for; as",
    "とともに": "together with; as ... happens, ...",
}


def is_grammar_token(part_of_speech: str) -> bool:
    return any(
        part_of_speech.startswith(prefix)
        for prefix in GRAMMAR_PART_OF_SPEECH_PREFIXES
    )


def lookup_grammar_override(
    *,
    lemma: str,
    surface: str,
    part_of_speech: str,
) -> str | None:
    if not is_grammar_token(part_of_speech):
        return None

    for key in (surface.strip(), lemma.strip()):
        if key in GRAMMAR_DEFINITION_OVERRIDES:
            return GRAMMAR_DEFINITION_OVERRIDES[key]

    return None


def format_learner_definition(entry: JMDEntry | None) -> str | None:
    if entry is None or not entry.senses:
        return None

    for sense in entry.senses:
        glosses = [gloss.text.strip() for gloss in sense.gloss if gloss.text and gloss.text.strip()]
        if glosses:
            return "; ".join(glosses[:2])

    return None


def get_learner_definition(
    *,
    lemma: str,
    surface: str,
    part_of_speech: str,
) -> str | None:
    grammar_override = lookup_grammar_override(
        lemma=lemma,
        surface=surface,
        part_of_speech=part_of_speech,
    )
    if grammar_override is not None:
        return grammar_override

    entry = lookup_entry(
        lemma,
        surface,
        prefer_kana_only=is_grammar_token(part_of_speech),
    )
    return format_learner_definition(entry)
