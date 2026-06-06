"use client";

import Link from "next/link";
import { useMemo } from "react";

import { loadReaderSession } from "@/features/reader/lib/session-storage";
import { routes } from "@/lib/constants/routes";

export function ReaderSessionView({
  sessionId,
}: {
  sessionId: string;
}) {
  const session = useMemo(() => loadReaderSession(sessionId), [sessionId]);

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

  return (
    <main>
      <p className="app-shell__eyebrow">Reader session</p>
      <h1>Analysis ready.</h1>
      <p className="page-copy">
        Session ID: {session.sessionId}
      </p>
      <div className="reader-session">
        <section className="reader-shell__workspace">
          <p className="reader-session__label">Original text</p>
          <p className="reader-session__text">{session.text}</p>
        </section>
        <aside className="reader-shell__panel">
          <p className="reader-shell__eyebrow">Token list</p>
          <h2 className="reader-shell__title">{session.tokens.length} tokens ready</h2>
          <ul className="reader-session__tokens">
            {session.tokens.map((token) => (
              <li key={token.id} className="reader-session__token">
                <span className="reader-session__surface">{token.surface}</span>
                <span className="reader-session__meta">
                  lemma: {token.lemma} · reading: {token.reading ?? "—"} · pos:{" "}
                  {token.partOfSpeech}
                </span>
                {token.definition ? (
                  <span className="reader-session__meta">{token.definition}</span>
                ) : null}
              </li>
            ))}
          </ul>
        </aside>
      </div>
    </main>
  );
}
