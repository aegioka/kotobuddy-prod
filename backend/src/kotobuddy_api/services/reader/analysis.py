from __future__ import annotations

from uuid import uuid4

from kotobuddy_api.services.language_engine.base import AnalyzedText
from kotobuddy_api.services.language_engine.registry import LanguageEngineRegistry


async def analyze_reader_text(
    text: str,
    *,
    language_code: str = "ja",
    registry: LanguageEngineRegistry | None = None,
) -> AnalyzedText:
    language_registry = registry or LanguageEngineRegistry()
    analyzed_text = await language_registry.get(language_code).analyze_text(text)
    analyzed_text.session_id = str(uuid4())
    return analyzed_text
