"use client";

import Link from "next/link";

import { useFlashcards } from "@/features/flashcards/hooks/use-flashcards";
import { routes } from "@/lib/constants/routes";

function formatCreatedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function FlashcardsPageView() {
  const { data, isLoading, isError, error } = useFlashcards();
  const flashcardCount = data?.items.length ?? 0;

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Flashcards</p>
      <h1>Your study list.</h1>
      <p className="page-copy">
        Save important words from real reading and keep them ready for upcoming review work.
      </p>
      {!isLoading && !isError && flashcardCount > 0 ? (
        <p className="reader-shell__eyebrow">{flashcardCount} flashcards in your study list</p>
      ) : null}

      {isLoading ? (
        <section className="library-empty-state">
          <h2>Loading flashcards...</h2>
        </section>
      ) : null}

      {isError ? (
        <section className="library-empty-state">
          <h2>Your flashcards could not be loaded.</h2>
          <p className="page-copy">
            {error instanceof Error ? error.message : "Try again in a moment."}
          </p>
        </section>
      ) : null}

      {!isLoading && !isError && data?.items.length === 0 ? (
        <section className="library-empty-state">
          <h2>No flashcards yet.</h2>
          <p className="page-copy">
            Add vocabulary from the Reader to start building a real study list from what you read.
          </p>
          <Link className="button-link button-link--primary" href={routes.reader}>
            Return to Reader
          </Link>
        </section>
      ) : null}

      {!isLoading && !isError && data && data.items.length > 0 ? (
        <section className="library-list" aria-label="Flashcards">
          {data.items.map((flashcard) => (
            <article className="library-card" key={flashcard.id}>
              <p className="reader-shell__eyebrow">Flashcard</p>
              <h2>{flashcard.lemma}</h2>
              <dl className="library-card__meta">
                <div>
                  <dt>Base form</dt>
                  <dd>{flashcard.lemma}</dd>
                </div>
                <div>
                  <dt>Seen as</dt>
                  <dd>{flashcard.surface}</dd>
                </div>
                <div>
                  <dt>Reading</dt>
                  <dd>{flashcard.reading ?? "—"}</dd>
                </div>
                <div>
                  <dt>Part of speech</dt>
                  <dd>{flashcard.partOfSpeech}</dd>
                </div>
                <div>
                  <dt>Added</dt>
                  <dd>{formatCreatedAt(flashcard.createdAt)}</dd>
                </div>
                <div>
                  <dt>Due</dt>
                  <dd>{flashcard.dueAt ? formatCreatedAt(flashcard.dueAt) : "Not reviewed yet"}</dd>
                </div>
              </dl>
              <p className="page-copy">
                {flashcard.definition ?? "A learner-friendly definition is not available yet."}
              </p>
              {flashcard.sourceTitle ? (
                flashcard.sourceTextId ? (
                  <Link
                    className="reader-token-detail__note flashcard-source-link"
                    href={`/library/texts/${flashcard.sourceTextId}`}
                  >
                    Source: {flashcard.sourceTitle}
                  </Link>
                ) : (
                  <p className="reader-token-detail__note">Source: {flashcard.sourceTitle}</p>
                )
              ) : null}
            </article>
          ))}
        </section>
      ) : null}
    </main>
  );
}
