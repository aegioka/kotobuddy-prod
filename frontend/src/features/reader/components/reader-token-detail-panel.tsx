"use client";

import { useMemo, useState } from "react";

import { useCreateFlashcard, useFlashcards } from "@/features/flashcards/hooks/use-flashcards";
import type { ReaderToken } from "@/features/reader/types";
import { ApiClientError } from "@/lib/api-client/errors";

type ReaderTokenDetailPanelProps = {
  token: ReaderToken;
  sourceTextId?: string | null;
  sourceTitle?: string | null;
  onClearSelection?: () => void;
  onJumpToSelection?: () => void;
  onJumpToTop?: () => void;
};

export function ReaderTokenDetailPanel({
  token,
  sourceTextId,
  sourceTitle,
  onClearSelection,
  onJumpToSelection,
  onJumpToTop,
}: ReaderTokenDetailPanelProps) {
  const { data } = useFlashcards();
  const createFlashcard = useCreateFlashcard();
  const [feedbackMessage, setFeedbackMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const hasFlashcard = useMemo(
    () => data?.items.some((flashcard) => flashcard.lemma === token.lemma) ?? false,
    [data, token.lemma],
  );

  async function handleAddFlashcard() {
    setFeedbackMessage(null);
    setErrorMessage(null);

    try {
      await createFlashcard.mutateAsync({
        lemma: token.lemma,
        surface: token.surface,
        reading: token.lemmaReading ?? token.reading,
        partOfSpeech: token.partOfSpeech,
        definition: token.definition,
        sourceTextId,
        sourceTitle,
      });
      setFeedbackMessage("Added to your study list.");
    } catch (error) {
      if (error instanceof ApiClientError) {
        setErrorMessage(error.message);
        return;
      }

      setErrorMessage("Something went wrong while saving this flashcard.");
    }
  }

  return (
    <div className="reader-token-detail">
      <p className="reader-shell__eyebrow">Selected token</p>
      <h2 className="reader-shell__title">{token.lemma}</h2>
      <dl className="reader-token-detail__grid">
        <div>
          <dt>Base form</dt>
          <dd>{token.lemma}</dd>
        </div>
        <div>
          <dt>Reading</dt>
          <dd>{token.lemmaReading ?? token.reading ?? "—"}</dd>
        </div>
        <div>
          <dt>Part of speech</dt>
          <dd>{token.partOfSpeech}</dd>
        </div>
        <div>
          <dt>Seen as</dt>
          <dd>{token.surface}</dd>
        </div>
      </dl>
      <p className="reader-shell__copy">
        {token.definition ?? "A learner-friendly definition is not available yet."}
      </p>
      <div className="reader-token-detail__actions">
        <button
          type="button"
          className="auth-submit"
          disabled={createFlashcard.isPending || hasFlashcard}
          onClick={handleAddFlashcard}
        >
          {createFlashcard.isPending
            ? "Saving..."
            : hasFlashcard
              ? "Already in study list"
              : "Add to Flashcards"}
        </button>
        {onJumpToSelection ? (
          <button
            type="button"
            className="button-link button-link--secondary"
            onClick={onJumpToSelection}
          >
            Return to selected word
          </button>
        ) : null}
        {onJumpToTop ? (
          <button
            type="button"
            className="button-link button-link--secondary"
            onClick={onJumpToTop}
          >
            Go to top
          </button>
        ) : null}
        {onClearSelection ? (
          <button
            type="button"
            className="button-link button-link--secondary"
            onClick={onClearSelection}
          >
            Clear selection
          </button>
        ) : null}
      </div>
      {feedbackMessage ? <p className="auth-form__success">{feedbackMessage}</p> : null}
      {errorMessage ? <p className="auth-form__error">{errorMessage}</p> : null}
      <p className="reader-token-detail__note">
        {hasFlashcard
          ? "Already in your study list."
          : "Saved flashcards become part of your study list for later review."}
      </p>
    </div>
  );
}
