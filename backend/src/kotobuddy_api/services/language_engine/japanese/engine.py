from kotobuddy_api.services.language_engine.base import (
    AnalyzedText,
    AnalyzedToken,
    LanguageEngine,
)
from kotobuddy_api.services.language_engine.japanese.definitions import get_learner_definition
from kotobuddy_api.services.language_engine.japanese.tokenizer import tokenize_japanese_text


class JapaneseLanguageEngine(LanguageEngine):
    language_code = "ja"

    async def analyze_text(self, text: str) -> AnalyzedText:
        parsed_tokens = tokenize_japanese_text(text)
        definition_cache: dict[str, str | None] = {}
        tokens = [
            AnalyzedToken(
                id=f"token-{index}",
                surface=token.surface,
                lemma=token.lemma,
                reading=token.reading,
                lemma_reading=token.lemma_reading,
                part_of_speech=token.part_of_speech,
                definition=self._resolve_definition(
                    token.lemma,
                    token.surface,
                    token.part_of_speech,
                    definition_cache,
                ),
                start_index=token.start_index,
                end_index=token.end_index,
            )
            for index, token in enumerate(parsed_tokens, start=1)
        ]
        return AnalyzedText(session_id="pending", text=text, tokens=tokens)

    @staticmethod
    def _resolve_definition(
        lemma: str,
        surface: str,
        part_of_speech: str,
        definition_cache: dict[str, str | None],
    ) -> str | None:
        lookup_key = f"{part_of_speech}|{lemma or surface}"
        if lookup_key not in definition_cache:
            definition_cache[lookup_key] = get_learner_definition(
                lemma=lemma,
                surface=surface,
                part_of_speech=part_of_speech,
            )

        return definition_cache[lookup_key]
