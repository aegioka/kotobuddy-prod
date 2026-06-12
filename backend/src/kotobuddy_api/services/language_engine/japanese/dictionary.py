from __future__ import annotations

from functools import lru_cache

from jamdict import Jamdict
from jamdict.jmdict import JMDEntry


@lru_cache(maxsize=1)
def get_dictionary() -> Jamdict:
    return Jamdict()


def lookup_entry(
    lemma: str,
    surface: str,
    *,
    prefer_kana_only: bool = False,
) -> JMDEntry | None:
    dictionary = get_dictionary()

    for query in dict.fromkeys([lemma, surface]):
        result = dictionary.lookup(query)
        if not result.entries:
            continue

        if prefer_kana_only:
            kana_only_entry = next(
                (entry for entry in result.entries if not entry.kanji_forms),
                None,
            )
            if kana_only_entry is not None:
                return kana_only_entry

        return result.entries[0]

    return None
