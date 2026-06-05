from kotobuddy_api.services.language_engine.base import AnalyzedText, LanguageEngine


class JapaneseLanguageEngine(LanguageEngine):
    language_code = "ja"

    async def analyze_text(self, text: str) -> AnalyzedText:
        return AnalyzedText(session_id="pending", text=text, tokens=[])
