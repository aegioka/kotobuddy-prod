from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.flashcards import FlashcardRepository
from kotobuddy_api.repositories.review_logs import ReviewLogRepository
from kotobuddy_api.repositories.saved_texts import SavedTextRepository
from kotobuddy_api.schemas.cards import (
    CreateFlashcardRequest,
    DeleteAllFlashcardsResponse,
    DeleteFlashcardResponse,
    FlashcardListResponse,
    FlashcardSummary,
)
from kotobuddy_api.services.flashcards.create import create_flashcard
from kotobuddy_api.services.language_engine.japanese.tokenizer import resolve_lemma_reading
from kotobuddy_api.services.flashcards.deck_queries import list_flashcards

router = APIRouter()


@router.get("", response_model=FlashcardListResponse)
async def list_cards(
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> FlashcardListResponse:
    snapshots = await list_flashcards(
        FlashcardRepository(session),
        user_id=user_id,
    )
    return FlashcardListResponse(
        items=[
            FlashcardSummary(
                id=snapshot.id,
                lemma=snapshot.lemma,
                surface=snapshot.surface,
                reading=snapshot.reading,
                part_of_speech=snapshot.part_of_speech,
                definition=snapshot.definition,
                source_text_id=snapshot.source_text_id,
                source_title=snapshot.source_title,
                due_at=snapshot.due_at,
                created_at=snapshot.created_at,
            )
            for snapshot in snapshots
        ]
    )


@router.post("", response_model=FlashcardSummary, status_code=status.HTTP_201_CREATED)
async def create_card(
    payload: CreateFlashcardRequest,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> FlashcardSummary:
    source_title = payload.source_title
    if payload.source_text_id:
        source_title = await SavedTextRepository(session).get_title_by_id_and_user_id(
            saved_text_id=payload.source_text_id,
            user_id=user_id,
        )
        if source_title is None:
            raise ApiError(
                code="saved_text_not_found",
                message="The source text for this flashcard could not be found.",
                status_code=404,
            )

    snapshot = await create_flashcard(
        FlashcardRepository(session),
        user_id=user_id,
        lemma=payload.lemma,
        surface=payload.surface,
        reading=resolve_lemma_reading(payload.lemma, payload.reading),
        part_of_speech=payload.part_of_speech,
        definition=payload.definition,
        source_text_id=payload.source_text_id,
        source_title=source_title,
    )
    await session.commit()
    return FlashcardSummary(
        id=snapshot.id,
        lemma=snapshot.lemma,
        surface=snapshot.surface,
        reading=snapshot.reading,
        part_of_speech=snapshot.part_of_speech,
        definition=snapshot.definition,
        source_text_id=snapshot.source_text_id,
        source_title=snapshot.source_title,
        due_at=snapshot.due_at,
        created_at=snapshot.created_at,
    )


@router.delete("/{flashcard_id}", response_model=DeleteFlashcardResponse)
async def delete_card(
    flashcard_id: str,
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> DeleteFlashcardResponse:
    flashcard_repository = FlashcardRepository(session)
    flashcard = await flashcard_repository.get_by_id_and_user_id(
        flashcard_id=flashcard_id,
        user_id=user_id,
    )
    if flashcard is None:
        raise ApiError(
            code="flashcard_not_found",
            message="This flashcard could not be found.",
            status_code=404,
        )

    await ReviewLogRepository(session).delete_by_flashcard_id(
        flashcard_id=flashcard_id,
        user_id=user_id,
    )
    await flashcard_repository.delete(flashcard)
    await session.commit()
    return DeleteFlashcardResponse(id=flashcard_id)


@router.delete("", response_model=DeleteAllFlashcardsResponse)
async def delete_all_cards(
    user_id: str = Depends(require_authenticated_user_id),
    _entitlement=Depends(require_active_entitlement),
    session: AsyncSession = Depends(db_session),
) -> DeleteAllFlashcardsResponse:
    await ReviewLogRepository(session).delete_by_user_id(user_id=user_id)
    deleted_count = await FlashcardRepository(session).delete_all_by_user_id(user_id=user_id)
    await session.commit()
    return DeleteAllFlashcardsResponse(count=deleted_count)
