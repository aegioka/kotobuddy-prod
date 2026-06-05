from kotobuddy_api.services.language_engine.base import LanguageEngine
from kotobuddy_api.services.language_engine.japanese.engine import JapaneseLanguageEngine


class LanguageEngineRegistry:
    def __init__(self) -> None:
        self._engines: dict[str, LanguageEngine] = {
            "ja": JapaneseLanguageEngine(),
        }

    def get(self, language_code: str) -> LanguageEngine:
        return self._engines[language_code]
