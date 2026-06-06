"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import { ReaderShell } from "@/components/reader/reader-shell";
import { ReaderInlineProse } from "@/features/reader/components/reader-inline-prose";
import { loadReaderSession } from "@/features/reader/lib/session-storage";
import { routes } from "@/lib/constants/routes";

export function ReaderSessionView({
  sessionId,
}: {
  sessionId: string;
}) {
  const session = useMemo(() => loadReaderSession(sessionId), [sessionId]);
  const [selectedTokenId, setSelectedTokenId] = useState<string | null>(null);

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
            <div className="reader-token-summary">
              <p className="reader-shell__eyebrow">Selected token</p>
              <h2 className="reader-shell__title">{selectedToken.surface}</h2>
              <p className="reader-token-summary__meta">
                lemma: {selectedToken.lemma}
              </p>
              <p className="reader-token-summary__meta">
                reading: {selectedToken.reading ?? "—"}
              </p>
              <p className="reader-token-summary__meta">
                part of speech: {selectedToken.partOfSpeech}
              </p>
              <p className="reader-shell__copy">
                {selectedToken.definition ?? "A learner-friendly definition is not available yet."}
              </p>
            </div>
          ) : (
            <div className="reader-token-summary">
              <p className="reader-shell__eyebrow">Token detail</p>
              <h2 className="reader-shell__title">Select a word in the passage.</h2>
              <p className="reader-shell__copy">
                Hover, focus, or tap a token to inspect it while keeping the text in reading view.
              </p>
            </div>
          )
        }
      >
        <section className="reader-session">
          <p className="reader-session__label">Original text</p>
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
