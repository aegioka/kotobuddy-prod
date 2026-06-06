"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { ReaderShell } from "@/components/reader/reader-shell";
import { useDeleteSavedText, useSavedText } from "@/features/library/hooks/use-library";
import { ReaderInlineProse } from "@/features/reader/components/reader-inline-prose";
import type { ReaderAnalysis } from "@/features/reader/types";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

function formatSavedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function SavedTextStudyView({ textId }: { textId: string }) {
  const router = useRouter();
  const { data, isLoading, isError, error } = useSavedText(textId);
  const deleteSavedText = useDeleteSavedText();
  const [selectedTokenId, setSelectedTokenId] = useState<string | null>(null);
  const [deleteErrorMessage, setDeleteErrorMessage] = useState<string | null>(null);
  const session = useMemo<ReaderAnalysis | null>(() => {
    if (!data) {
      return null;
    }

    return {
      sessionId: data.id,
      text: data.text,
      tokens: data.tokens,
    };
  }, [data]);

  if (isLoading) {
    return (
      <main>
        <p className="app-shell__eyebrow">Saved text</p>
        <h1>Reopening saved analysis...</h1>
      </main>
    );
  }

  if (isError || !data || !session) {
    return (
      <main>
        <p className="app-shell__eyebrow">Saved text</p>
        <h1>This saved text could not be loaded.</h1>
        <p className="page-copy">
          {error instanceof Error
            ? error.message
            : "Try returning to the Library and reopening the text."}
        </p>
        <Link className="button-link button-link--secondary" href={routes.library}>
          Return to Library
        </Link>
      </main>
    );
  }

  const selectedToken = session.tokens.find((token) => token.id === selectedTokenId) ?? null;

  async function handleDelete() {
    if (!data) {
      setDeleteErrorMessage("This saved text is unavailable.");
      return;
    }

    const confirmed = window.confirm(
      `Delete "${data.title}" from your library? The folder will remain in place.`,
    );
    if (!confirmed) {
      return;
    }

    setDeleteErrorMessage(null);

    try {
      const response = await deleteSavedText.mutateAsync(textId);
      if (response.folderId) {
        router.push(`/library/folders/${response.folderId}`);
        return;
      }

      router.push(routes.library);
    } catch (mutationError) {
      if (mutationError instanceof ApiClientError) {
        setDeleteErrorMessage(mutationError.message);
        return;
      }

      setDeleteErrorMessage("Something went wrong while deleting this saved text.");
    }
  }

  return (
    <main className="saved-text-page">
      <p className="app-shell__eyebrow">Saved text</p>
      <h1>{data.title}</h1>
      <div className="saved-text-page__meta">
        <span>Saved {formatSavedAt(data.createdAt)}</span>
        {data.folderName ? <span>Folder: {data.folderName}</span> : null}
      </div>
      <p className="page-copy">
        This study view is rendered from the saved analysis snapshot, so reopening it does not
        force a new parser run.
      </p>
      <div className="saved-text-page__actions">
        <Link className="button-link button-link--secondary" href={routes.library}>
          Back to Library
        </Link>
        <button
          type="button"
          className="danger-button"
          disabled={deleteSavedText.isPending}
          onClick={handleDelete}
        >
          {deleteSavedText.isPending ? "Deleting..." : "Delete saved text"}
        </button>
      </div>
      {deleteErrorMessage ? <p className="auth-form__error">{deleteErrorMessage}</p> : null}
      <ReaderShell
        panel={
          selectedToken ? (
            <div className="reader-token-detail">
              <p className="reader-shell__eyebrow">Selected token</p>
              <h2 className="reader-shell__title">{selectedToken.surface}</h2>
              <dl className="reader-token-detail__grid">
                <div>
                  <dt>Surface</dt>
                  <dd>{selectedToken.surface}</dd>
                </div>
                <div>
                  <dt>Lemma</dt>
                  <dd>{selectedToken.lemma}</dd>
                </div>
                <div>
                  <dt>Reading</dt>
                  <dd>{selectedToken.reading ?? "—"}</dd>
                </div>
                <div>
                  <dt>Part of speech</dt>
                  <dd>{selectedToken.partOfSpeech}</dd>
                </div>
              </dl>
              <p className="reader-shell__copy">
                {selectedToken.definition ?? "A learner-friendly definition is not available yet."}
              </p>
            </div>
          ) : (
            <div className="reader-token-detail">
              <p className="reader-shell__eyebrow">Token detail</p>
              <h2 className="reader-shell__title">Select a word in the passage.</h2>
              <p className="reader-shell__copy">
                Reopened texts keep the same inline reading interaction as fresh analysis.
              </p>
            </div>
          )
        }
      >
        <section className="reader-session">
          <p className="reader-session__label">Saved passage</p>
          <ReaderInlineProse
            session={session}
            selectedTokenId={selectedTokenId}
            onSelectToken={setSelectedTokenId}
          />
        </section>
      </ReaderShell>
    </main>
  );
}
