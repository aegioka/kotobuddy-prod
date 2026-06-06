"use client";

import Link from "next/link";
import { useEffect, useEffectEvent, useMemo, useState } from "react";

import { useReviewQueue, useSubmitReviewAnswer } from "@/features/review/hooks/use-review";
import type { ReviewRating } from "@/features/review/types";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function ReviewPageView() {
  const { data, isLoading, isError, error } = useReviewQueue();
  const answerReview = useSubmitReviewAnswer();
  const [answeredCardIds, setAnsweredCardIds] = useState<string[]>([]);
  const [answeredCount, setAnsweredCount] = useState(0);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const dueCount = data?.dueCount ?? 0;
  const visibleCards = useMemo(
    () => data?.items.filter((card) => !answeredCardIds.includes(card.id)) ?? [],
    [answeredCardIds, data?.items],
  );
  const currentCard = visibleCards[0] ?? null;
  const totalCards = useMemo(() => {
    return visibleCards.length + answeredCount;
  }, [answeredCount, visibleCards.length]);
  const sessionStatusLabel = useMemo(() => {
    if (currentCard || answeredCount > 0) {
      return `${visibleCards.length} cards left in this session`;
    }

    return `${dueCount} cards due right now`;
  }, [answeredCount, currentCard, dueCount, visibleCards.length]);

  async function handleAnswer(rating: ReviewRating) {
    if (!currentCard) {
      return;
    }

    setErrorMessage(null);

    try {
      await answerReview.mutateAsync({
        flashcardId: currentCard.id,
        response: rating,
      });
      setAnsweredCount((count) => count + 1);
      setAnsweredCardIds((ids) => [...ids, currentCard.id]);
    } catch (mutationError) {
      if (mutationError instanceof ApiClientError) {
        setErrorMessage(mutationError.message);
        return;
      }

      setErrorMessage("Something went wrong while saving that review answer.");
    }
  }

  const handleKeyboardAnswer = useEffectEvent((key: string) => {
    const rating = getKeyboardRating(key);
    if (!rating) {
      return;
    }

    void handleAnswer(rating);
  });

  useEffect(() => {
    if (!currentCard || answerReview.isPending) {
      return;
    }

    function handleKeydown(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      const tagName = target?.tagName ?? "";
      if (
        tagName === "INPUT" ||
        tagName === "TEXTAREA" ||
        tagName === "SELECT" ||
        tagName === "BUTTON" ||
        tagName === "A"
      ) {
        return;
      }

      if (!getKeyboardRating(event.key)) {
        return;
      }
      event.preventDefault();
      handleKeyboardAnswer(event.key);
    }

    window.addEventListener("keydown", handleKeydown);
    return () => window.removeEventListener("keydown", handleKeydown);
  }, [answerReview.isPending, currentCard]);

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Review</p>
      <h1>Your review session.</h1>
      <p className="page-copy">
        Review stays grounded in what you have actually saved from reading, with scheduling that
        updates after every answer.
      </p>

      {!isLoading && !isError ? (
        <p className="reader-shell__eyebrow">{sessionStatusLabel}</p>
      ) : null}

      {isLoading ? (
        <section className="library-empty-state">
          <h2>Loading your due cards...</h2>
        </section>
      ) : null}

      {isError ? (
        <section className="library-empty-state">
          <h2>Your review queue could not be loaded.</h2>
          <p className="page-copy">
            {error instanceof Error ? error.message : "Try again in a moment."}
          </p>
        </section>
      ) : null}

      {!isLoading && !isError && dueCount === 0 ? (
        <section className="library-empty-state">
          <h2>No cards are due right now.</h2>
          <p className="page-copy">
            Keep reading or return later once your study list has new due work waiting for you.
          </p>
          <div className="saved-text-page__actions">
            <Link className="button-link button-link--primary" href={routes.reader}>
              Return to Reader
            </Link>
            <Link className="button-link button-link--secondary" href={routes.flashcards}>
              Open Flashcards
            </Link>
          </div>
        </section>
      ) : null}

      {!isLoading && !isError && currentCard ? (
        <section className="review-session" aria-label="Review session">
          <div className="review-session__meta">
            <p className="reader-shell__eyebrow">Due card</p>
            <p className="review-session__progress">
              Card {answeredCount + 1} of {totalCards}
            </p>
          </div>
          <article className="library-card review-session__card">
            <h2>{currentCard.surface}</h2>
            <dl className="library-card__meta">
              <div>
                <dt>Lemma</dt>
                <dd>{currentCard.lemma}</dd>
              </div>
              <div>
                <dt>Reading</dt>
                <dd>{currentCard.reading ?? "—"}</dd>
              </div>
              <div>
                <dt>Reviews</dt>
                <dd>{currentCard.reviewCount}</dd>
              </div>
              <div>
                <dt>Interval</dt>
                <dd>
                  {currentCard.intervalDays === 0 ? "New card" : `${currentCard.intervalDays} day(s)`}
                </dd>
              </div>
              <div>
                <dt>Ease</dt>
                <dd>{currentCard.easeFactor.toFixed(2)}</dd>
              </div>
              <div>
                <dt>Due</dt>
                <dd>{currentCard.dueAt ? formatDateTime(currentCard.dueAt) : "Ready now"}</dd>
              </div>
            </dl>
            <p className="review-session__definition">
              {currentCard.definition ?? "A learner-friendly definition is not available yet."}
            </p>
            {currentCard.sourceTitle ? (
              currentCard.sourceTextId ? (
                <Link
                  className="reader-token-detail__note flashcard-source-link"
                  href={`/library/texts/${currentCard.sourceTextId}`}
                >
                  Source: {currentCard.sourceTitle}
                </Link>
              ) : (
                <p className="reader-token-detail__note">Source: {currentCard.sourceTitle}</p>
              )
            ) : null}
            <div className="review-session__actions" role="group" aria-label="Review actions">
              <button
                type="button"
                className="review-action review-action--again"
                aria-keyshortcuts="1 A"
                disabled={answerReview.isPending}
                onClick={() => void handleAnswer("again")}
              >
                <span>Again</span>
                <small>1 / A</small>
              </button>
              <button
                type="button"
                className="review-action review-action--hard"
                aria-keyshortcuts="2 H"
                disabled={answerReview.isPending}
                onClick={() => void handleAnswer("hard")}
              >
                <span>Hard</span>
                <small>2 / H</small>
              </button>
              <button
                type="button"
                className="review-action review-action--good"
                aria-keyshortcuts="3 G"
                disabled={answerReview.isPending}
                onClick={() => void handleAnswer("good")}
              >
                <span>{answerReview.isPending ? "Saving..." : "Good"}</span>
                <small>3 / G</small>
              </button>
              <button
                type="button"
                className="review-action review-action--easy"
                aria-keyshortcuts="4 E"
                disabled={answerReview.isPending}
                onClick={() => void handleAnswer("easy")}
              >
                <span>Easy</span>
                <small>4 / E</small>
              </button>
            </div>
            <p className="reader-token-detail__note">
              Use the buttons or press 1-4 on your keyboard for a quick, focused review loop.
            </p>
            {errorMessage ? <p className="auth-form__error">{errorMessage}</p> : null}
          </article>
        </section>
      ) : null}

      {!isLoading && !isError && visibleCards.length === 0 && answeredCount > 0 ? (
        <section className="library-empty-state">
          <h2>Session complete.</h2>
          <p className="page-copy">
            You finished {answeredCount} due {answeredCount === 1 ? "card" : "cards"}. The next
            review dates have already been updated.
          </p>
          <div className="saved-text-page__actions">
            <Link className="button-link button-link--primary" href={routes.reader}>
              Return to Reader
            </Link>
            <Link className="button-link button-link--secondary" href={routes.flashcards}>
              Open Flashcards
            </Link>
          </div>
        </section>
      ) : null}
    </main>
  );
}

function getKeyboardRating(key: string): ReviewRating | null {
  const normalized = key.toLowerCase();
  if (normalized === "1" || normalized === "a") {
    return "again";
  }
  if (normalized === "2" || normalized === "h") {
    return "hard";
  }
  if (normalized === "3" || normalized === "g") {
    return "good";
  }
  if (normalized === "4" || normalized === "e") {
    return "easy";
  }

  return null;
}
