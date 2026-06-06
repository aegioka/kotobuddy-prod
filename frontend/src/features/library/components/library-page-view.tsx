"use client";

import Link from "next/link";

import { useSavedTexts } from "@/features/library/hooks/use-library";
import { routes } from "@/lib/constants/routes";

function formatSavedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function LibraryPageView() {
  const { data, isLoading, isError, error } = useSavedTexts();

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Library</p>
      <h1>Your saved reading sessions.</h1>
      <p className="page-copy">
        Save analyzed passages from the Reader to turn one-off reading moments into a durable
        study library.
      </p>

      {isLoading ? (
        <section className="library-empty-state">
          <h2>Loading your library...</h2>
        </section>
      ) : null}

      {isError ? (
        <section className="library-empty-state">
          <h2>Your library could not be loaded.</h2>
          <p className="page-copy">
            {error instanceof Error
              ? error.message
              : "Try refreshing the page in a moment."}
          </p>
        </section>
      ) : null}

      {!isLoading && !isError && data?.items.length === 0 ? (
        <section className="library-empty-state">
          <p className="reader-shell__eyebrow">No saved texts yet</p>
          <h2>Start in the Reader, then save the passage you want to keep.</h2>
          <p className="page-copy">
            Your saved texts will appear here with their original titles and token counts.
          </p>
          <Link className="button-link button-link--primary" href={routes.reader}>
            Open Reader
          </Link>
        </section>
      ) : null}

      {!isLoading && !isError && data && data.items.length > 0 ? (
        <section className="library-list" aria-label="Saved texts">
          {data.items.map((savedText) => (
            <article className="library-card" key={savedText.id}>
              <p className="reader-shell__eyebrow">Saved text</p>
              <h2>{savedText.title}</h2>
              <dl className="library-card__meta">
                <div>
                  <dt>Saved</dt>
                  <dd>{formatSavedAt(savedText.createdAt)}</dd>
                </div>
                <div>
                  <dt>Tokens</dt>
                  <dd>{savedText.tokenCount}</dd>
                </div>
              </dl>
            </article>
          ))}
        </section>
      ) : null}
    </main>
  );
}
