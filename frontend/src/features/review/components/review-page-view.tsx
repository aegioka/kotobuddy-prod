"use client";

import Link from "next/link";

import { useReviewQueue } from "@/features/review/hooks/use-review";
import { routes } from "@/lib/constants/routes";

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function ReviewPageView() {
  const { data, isLoading, isError, error } = useReviewQueue();
  const dueCount = data?.dueCount ?? 0;

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Review</p>
      <h1>Your due queue.</h1>
      <p className="page-copy">
        Review stays grounded in what you have actually saved from reading, with scheduling that
        updates after every answer.
      </p>

      {!isLoading && !isError ? (
        <p className="reader-shell__eyebrow">{dueCount} cards due right now</p>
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

      {!isLoading && !isError && data && dueCount > 0 ? (
        <section className="library-list" aria-label="Due flashcards">
          {data.items.map((card) => (
            <article className="library-card" key={card.id}>
              <p className="reader-shell__eyebrow">Due card</p>
              <h2>{card.surface}</h2>
              <dl className="library-card__meta">
                <div>
                  <dt>Lemma</dt>
                  <dd>{card.lemma}</dd>
                </div>
                <div>
                  <dt>Reading</dt>
                  <dd>{card.reading ?? "—"}</dd>
                </div>
                <div>
                  <dt>Reviews</dt>
                  <dd>{card.reviewCount}</dd>
                </div>
                <div>
                  <dt>Interval</dt>
                  <dd>{card.intervalDays === 0 ? "New" : `${card.intervalDays} day(s)`}</dd>
                </div>
                <div>
                  <dt>Ease</dt>
                  <dd>{card.easeFactor.toFixed(2)}</dd>
                </div>
                <div>
                  <dt>Due</dt>
                  <dd>{card.dueAt ? formatDateTime(card.dueAt) : "Ready now"}</dd>
                </div>
              </dl>
              <p className="page-copy">
                {card.definition ?? "A learner-friendly definition is not available yet."}
              </p>
              {card.sourceTitle ? (
                card.sourceTextId ? (
                  <Link
                    className="reader-token-detail__note flashcard-source-link"
                    href={`/library/texts/${card.sourceTextId}`}
                  >
                    Source: {card.sourceTitle}
                  </Link>
                ) : (
                  <p className="reader-token-detail__note">Source: {card.sourceTitle}</p>
                )
              ) : null}
            </article>
          ))}
        </section>
      ) : null}
    </main>
  );
}
