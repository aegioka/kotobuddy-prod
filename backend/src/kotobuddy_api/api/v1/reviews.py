from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.repositories.review_logs import ReviewLogRepository
from kotobuddy_api.schemas.reviews import (
    ReviewCardSummary,
    ReviewQueueResponse,
    SubmitReviewAnswerRequest,
    SubmitReviewAnswerResponse,
)
from kotobuddy_api.services.reviews.answer import submit_review_answer
from kotobuddy_api.services.reviews.due_cards import list_due_cards

router = APIRouter()


@router.get("/due", response_model=ReviewQueueResponse)
async def due_reviews(
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> ReviewQueueResponse:
    snapshots = await list_due_cards(
        FlashcardRepository(session),
        user_id=user_id,
    )
    return ReviewQueueResponse(
        due_count=len(snapshots),
        items=[
            ReviewCardSummary(
                id=snapshot.id,
                lemma=snapshot.lemma,
                surface=snapshot.surface,
                reading=snapshot.reading,
                part_of_speech=snapshot.part_of_speech,
                definition=snapshot.definition,
                source_text_id=snapshot.source_text_id,
                source_title=snapshot.source_title,
                due_at=snapshot.due_at,
                last_reviewed_at=snapshot.last_reviewed_at,
                interval_days=snapshot.interval_days,
                ease_factor=snapshot.ease_factor,
                review_count=snapshot.review_count,
                lapses=snapshot.lapses,
                created_at=snapshot.created_at,
            )
            for snapshot in snapshots
        ],
    )


@router.post("/answer", response_model=SubmitReviewAnswerResponse)
async def answer_review(
    payload: SubmitReviewAnswerRequest,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> SubmitReviewAnswerResponse:
    answer = await submit_review_answer(
        FlashcardRepository(session),
        ReviewLogRepository(session),
        user_id=user_id,
        flashcard_id=payload.flashcard_id,
        response=payload.response,
    )
    await session.commit()
    return SubmitReviewAnswerResponse(
        flashcard=ReviewCardSummary(
            id=answer.flashcard.id,
            lemma=answer.flashcard.lemma,
            surface=answer.flashcard.surface,
            reading=answer.flashcard.reading,
            part_of_speech=answer.flashcard.part_of_speech,
            definition=answer.flashcard.definition,
            source_text_id=answer.flashcard.source_text_id,
            source_title=answer.flashcard.source_title,
            due_at=answer.flashcard.due_at,
            last_reviewed_at=answer.flashcard.last_reviewed_at,
            interval_days=answer.flashcard.interval_days,
            ease_factor=answer.flashcard.ease_factor,
            review_count=answer.flashcard.review_count,
            lapses=answer.flashcard.lapses,
            created_at=answer.flashcard.created_at,
        ),
        reviewed_at=answer.reviewed_at,
    )
