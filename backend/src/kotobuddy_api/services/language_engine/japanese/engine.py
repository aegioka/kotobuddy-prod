from kotobuddy_api.services.language_engine.base import (
    AnalyzedText,
    AnalyzedToken,
    LanguageEngine,
)
from kotobuddy_api.services.language_engine.japanese.tokenizer import tokenize_japanese_text


class JapaneseLanguageEngine(LanguageEngine):
    language_code = "ja"

    async def analyze_text(self, text: str) -> AnalyzedText:
        token_surfaces = tokenize_japanese_text(text)
        tokens = [
            AnalyzedToken(
                id=f"token-{index}",
                surface=surface,
                lemma=surface,
                reading=None,
                part_of_speech="unknown",
                definition=None,
            )
            for index, surface in enumerate(token_surfaces, start=1)
        ]
        return AnalyzedText(session_id="pending", text=text, tokens=tokens)
