"use client";

import Link from "next/link";

import type { SavedText } from "@/features/library/types";
import { useFolders, useSavedTexts } from "@/features/library/hooks/use-library";
import { routes } from "@/lib/constants/routes";

function formatSavedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function LibraryPageView() {
  const savedTextsQuery = useSavedTexts();
  const foldersQuery = useFolders();
  const { data, isLoading, isError, error } = savedTextsQuery;
  const folders = foldersQuery.data?.items ?? [];
  const unfolderedTexts = (data?.items ?? []).filter((savedText) => !savedText.folderId);

  function renderSavedTextCard(savedText: SavedText) {
    return (
      <Link className="library-card-link" href={`/library/texts/${savedText.id}`} key={savedText.id}>
        <article className="library-card">
          <p className="reader-shell__eyebrow">
            {savedText.folderName ? `Saved in ${savedText.folderName}` : "Saved text"}
          </p>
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
      </Link>
    );
  }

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
        <div className="library-groups">
          <section className="library-folder-strip" aria-label="Folders">
            {folders.length > 0 ? (
              folders.map((folder) => (
                <Link
                  className="library-folder-card-link"
                  href={`/library/folders/${folder.id}`}
                  key={folder.id}
                >
                  <article className="library-folder-card">
                    <p className="reader-shell__eyebrow">Folder</p>
                    <h2>{folder.name}</h2>
                    <p className="page-copy">
                      {folder.textCount} saved {folder.textCount === 1 ? "text" : "texts"}
                    </p>
                  </article>
                </Link>
              ))
            ) : (
              <article className="library-folder-card library-folder-card--empty">
                <p className="reader-shell__eyebrow">Folders</p>
                <h2>No folders yet.</h2>
                <p className="page-copy">
                  Create folders from the Reader save flow to keep book pages and source material
                  grouped together.
                </p>
              </article>
            )}
          </section>

          {folders.map((folder) => {
            const groupedTexts = data.items.filter((savedText) => savedText.folderId === folder.id);
            if (groupedTexts.length === 0) {
              return null;
            }

            return (
              <section className="library-list" aria-label={folder.name} key={folder.id}>
                <div className="library-section-heading">
                  <p className="reader-shell__eyebrow">Source folder</p>
                  <h2>{folder.name}</h2>
                </div>
                {groupedTexts.map(renderSavedTextCard)}
              </section>
            );
          })}

          {unfolderedTexts.length > 0 ? (
            <section className="library-list" aria-label="Unfoldered texts">
              <div className="library-section-heading">
                <p className="reader-shell__eyebrow">Unfoldered</p>
                <h2>Saved texts not yet grouped into a source folder.</h2>
              </div>
              {unfolderedTexts.map(renderSavedTextCard)}
            </section>
          ) : null}
        </div>
      ) : null}
    </main>
  );
}
