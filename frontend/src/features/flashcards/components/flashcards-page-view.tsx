"use client";

import Link from "next/link";
import { useState } from "react";

import {
  useDeleteAllFlashcards,
  useDeleteFlashcard,
  useFlashcards,
} from "@/features/flashcards/hooks/use-flashcards";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

function formatCreatedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function FlashcardsPageView() {
  const { data, isLoading, isError, error } = useFlashcards();
  const deleteFlashcardMutation = useDeleteFlashcard();
  const deleteAllFlashcardsMutation = useDeleteAllFlashcards();
  const [actionError, setActionError] = useState<string | null>(null);
  const flashcardCount = data?.items.length ?? 0;

  async function handleDeleteFlashcard(flashcardId: string, lemma: string) {
    const confirmed = window.confirm(
      `Are you sure you want to delete the flashcard for "${lemma}"?`,
    );
    if (!confirmed) {
      return;
    }

    setActionError(null);

    try {
      await deleteFlashcardMutation.mutateAsync(flashcardId);
    } catch (mutationError) {
      if (mutationError instanceof ApiClientError) {
        setActionError(mutationError.message);
        return;
      }

      setActionError("Something went wrong while deleting that flashcard.");
    }
  }

  async function handleDeleteAllFlashcards() {
    const confirmed = window.confirm(
      "Are you sure you want to delete all flashcards for this account? This cannot be undone.",
    );
    if (!confirmed) {
      return;
    }

    setActionError(null);

    try {
      await deleteAllFlashcardsMutation.mutateAsync();
    } catch (mutationError) {
      if (mutationError instanceof ApiClientError) {
        setActionError(mutationError.message);
        return;
      }

      setActionError("Something went wrong while deleting your flashcards.");
    }
  }

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Flashcards</p>
      <h1>Your study list.</h1>
      <p className="page-copy">
        Save important words from real reading and keep them ready for upcoming review work.
      </p>
      {actionError ? <p className="auth-form__error">{actionError}</p> : null}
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
              <div className="saved-text-page__actions">
                <button
                  type="button"
                  className="danger-button"
                  disabled={deleteFlashcardMutation.isPending || deleteAllFlashcardsMutation.isPending}
                  onClick={() => {
                    void handleDeleteFlashcard(flashcard.id, flashcard.lemma);
                  }}
                >
                  {deleteFlashcardMutation.isPending ? "Deleting..." : "Delete flashcard"}
                </button>
              </div>
            </article>
          ))}
        </section>
      ) : null}

      {!isLoading && !isError && data && data.items.length > 0 ? (
        <div className="saved-text-page__actions">
          <button
            type="button"
            className="danger-button"
            disabled={deleteAllFlashcardsMutation.isPending || deleteFlashcardMutation.isPending}
            onClick={() => {
              void handleDeleteAllFlashcards();
            }}
          >
            {deleteAllFlashcardsMutation.isPending ? "Deleting all..." : "Delete all cards"}
          </button>
        </div>
      ) : null}
    </main>
  );
}
