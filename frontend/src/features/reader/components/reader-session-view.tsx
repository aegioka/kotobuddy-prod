"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ReaderShell } from "@/components/reader/reader-shell";
import { ReaderInlineProse } from "@/features/reader/components/reader-inline-prose";
import {
  loadReaderSession,
  loadSelectedTokenId,
  saveSelectedTokenId,
} from "@/features/reader/lib/session-storage";
import { routes } from "@/lib/constants/routes";

export function ReaderSessionView({
  sessionId,
}: {
  sessionId: string;
}) {
  const session = useMemo(() => loadReaderSession(sessionId), [sessionId]);
  const [storedSelectedTokenId, setStoredSelectedTokenId] = useState<string | null>(() =>
    loadSelectedTokenId(sessionId),
  );
  const selectedTokenId = useMemo(() => {
    if (!session || !storedSelectedTokenId) {
      return null;
    }

    return session.tokens.some((token) => token.id === storedSelectedTokenId)
      ? storedSelectedTokenId
      : null;
  }, [session, storedSelectedTokenId]);

  useEffect(() => {
    saveSelectedTokenId(sessionId, selectedTokenId);
  }, [selectedTokenId, sessionId]);

  if (!session) {
    return (
      <main>
        <p className="app-shell__eyebrow">Reader session</p>
        <h1>Session data is unavailable.</h1>
        <p className="page-copy">
          This first implementation stores unsaved analysis locally for the active browser session.
          Paste the passage again to regenerate the Reader state.
        </p>
        <Link className="button-link button-link--secondary" href={routes.reader}>
          Return to Reader
        </Link>
      </main>
    );
  }

  const selectedToken = session.tokens.find((token) => token.id === selectedTokenId) ?? null;

  return (
    <main>
      <p className="app-shell__eyebrow">Reader session</p>
      <h1>Analysis ready.</h1>
      <p className="page-copy">
        Session ID: {session.sessionId}
      </p>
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
              <div className="reader-token-detail__actions">
                <button type="button" className="auth-submit" disabled>
                  Add to Flashcards
                </button>
                <button
                  type="button"
                  className="button-link button-link--secondary"
                  onClick={() => setStoredSelectedTokenId(null)}
                >
                  Clear selection
                </button>
              </div>
              <p className="reader-token-detail__note">
                Flashcard saving connects in Epic 4. Your selected token will stay open for this
                browser session until you clear it or replace it with another word.
              </p>
            </div>
          ) : (
            <div className="reader-token-detail">
              <p className="reader-shell__eyebrow">Token detail</p>
              <h2 className="reader-shell__title">Select a word in the passage.</h2>
              <p className="reader-shell__copy">
                Hover, focus, or tap a token to inspect it while keeping the text in reading view.
              </p>
              <div className="reader-token-detail__empty">
                The detail panel will hold vocabulary context, readings, and flashcard actions for
                the active token without forcing you out of the passage.
              </div>
            </div>
          )
        }
      >
        <section className="reader-session">
          <p className="reader-session__label">Original text</p>
          <ReaderInlineProse
            session={session}
            selectedTokenId={selectedTokenId}
            onSelectToken={setStoredSelectedTokenId}
          />
        </section>
      </ReaderShell>
    </main>
  );
}
