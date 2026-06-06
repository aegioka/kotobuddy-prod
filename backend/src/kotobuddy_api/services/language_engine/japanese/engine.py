from kotobuddy_api.services.language_engine.base import (
    AnalyzedText,
    AnalyzedToken,
    LanguageEngine,
)
from kotobuddy_api.services.language_engine.japanese.definitions import format_learner_definition
from kotobuddy_api.services.language_engine.japanese.dictionary import lookup_entry
from kotobuddy_api.services.language_engine.japanese.tokenizer import tokenize_japanese_text


class JapaneseLanguageEngine(LanguageEngine):
    language_code = "ja"

    async def analyze_text(self, text: str) -> AnalyzedText:
        parsed_tokens = tokenize_japanese_text(text)
        tokens = [
            AnalyzedToken(
                id=f"token-{index}",
                surface=token.surface,
                lemma=token.lemma,
                reading=token.reading,
                part_of_speech=token.part_of_speech,
                definition=format_learner_definition(lookup_entry(token.lemma, token.surface)),
                start_index=token.start_index,
                end_index=token.end_index,
            )
            for index, token in enumerate(parsed_tokens, start=1)
        ]
        return AnalyzedText(session_id="pending", text=text, tokens=tokens)
