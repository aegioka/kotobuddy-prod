from fastapi import APIRouter, Depends

from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.schemas.reader import AnalyzeTextRequest, AnalyzeTextResponse, ReaderTokenResponse
from kotobuddy_api.services.reader.analysis import analyze_reader_text

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeTextResponse)
async def analyze_text(
    payload: AnalyzeTextRequest,
    _entitlement=Depends(require_active_entitlement),
) -> AnalyzeTextResponse:
    analyzed_text = await analyze_reader_text(payload.text)
    return AnalyzeTextResponse(
        session_id=analyzed_text.session_id,
        text=analyzed_text.text,
        tokens=[
            ReaderTokenResponse(
                id=token.id,
                surface=token.surface,
                lemma=token.lemma,
                reading=token.reading,
                lemma_reading=token.lemma_reading,
                part_of_speech=token.part_of_speech,
                definition=token.definition,
                start_index=token.start_index,
                end_index=token.end_index,
            )
            for token in analyzed_text.tokens
        ],
    )
