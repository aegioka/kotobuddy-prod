from __future__ import annotations

from functools import lru_cache

from jamdict import Jamdict
from jamdict.jmdict import JMDEntry


@lru_cache(maxsize=1)
def get_dictionary() -> Jamdict:
    return Jamdict()


def lookup_entry(lemma: str, surface: str) -> JMDEntry | None:
    dictionary = get_dictionary()

    for query in dict.fromkeys([lemma, surface]):
        result = dictionary.lookup(query)
        if result.entries:
            return result.entries[0]

    return None
