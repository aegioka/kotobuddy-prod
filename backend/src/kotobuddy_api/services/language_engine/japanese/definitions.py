from __future__ import annotations

from jamdict.jmdict import JMDEntry


def format_learner_definition(entry: JMDEntry | None) -> str | None:
    if entry is None or not entry.senses:
        return None

    for sense in entry.senses:
        glosses = [gloss.text.strip() for gloss in sense.gloss if gloss.text and gloss.text.strip()]
        if glosses:
            return "; ".join(glosses[:2])

    return None
