"use client";

import Link from "next/link";

import { useFolders, useSavedTexts } from "@/features/library/hooks/use-library";
import { routes } from "@/lib/constants/routes";

function formatSavedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function FolderDetailView({ folderId }: { folderId: string }) {
  const foldersQuery = useFolders();
  const savedTextsQuery = useSavedTexts(folderId);
  const folder = foldersQuery.data?.items.find((item) => item.id === folderId) ?? null;

  if (foldersQuery.isLoading || savedTextsQuery.isLoading) {
    return (
      <main>
        <p className="app-shell__eyebrow">Folder</p>
        <h1>Loading folder...</h1>
      </main>
    );
  }

  if (foldersQuery.isError || savedTextsQuery.isError || !folder) {
    return (
      <main>
        <p className="app-shell__eyebrow">Folder</p>
        <h1>This folder could not be loaded.</h1>
        <p className="page-copy">
          Try returning to the Library and reopening the folder from there.
        </p>
        <Link className="button-link button-link--secondary" href={routes.library}>
          Return to Library
        </Link>
      </main>
    );
  }

  return (
    <main className="library-page">
      <p className="app-shell__eyebrow">Folder</p>
      <h1>{folder.name}</h1>
      <p className="page-copy">
        {folder.textCount} saved {folder.textCount === 1 ? "text" : "texts"} in this source
        folder.
      </p>

      {savedTextsQuery.data?.items.length === 0 ? (
        <section className="library-empty-state">
          <h2>This folder is empty right now.</h2>
          <p className="page-copy">
            Save another analyzed passage into {folder.name} from the Reader to keep the source
            together.
          </p>
        </section>
      ) : (
        <section className="library-list" aria-label={folder.name}>
          {savedTextsQuery.data?.items.map((savedText) => (
            <Link
              className="library-card-link"
              href={`/library/texts/${savedText.id}`}
              key={savedText.id}
            >
              <article className="library-card">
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
            </Link>
          ))}
        </section>
      )}
    </main>
  );
}
