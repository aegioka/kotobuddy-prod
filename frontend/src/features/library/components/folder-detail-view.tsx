"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import {
  useDeleteFolder,
  useFolders,
  useSavedTexts,
} from "@/features/library/hooks/use-library";
import type { DeleteFolderMode } from "@/features/library/types";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

function formatSavedAt(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function FolderDetailView({ folderId }: { folderId: string }) {
  const router = useRouter();
  const foldersQuery = useFolders();
  const savedTextsQuery = useSavedTexts(folderId);
  const deleteFolder = useDeleteFolder();
  const folder = foldersQuery.data?.items.find((item) => item.id === folderId) ?? null;
  const [pendingDeleteMode, setPendingDeleteMode] = useState<DeleteFolderMode | null>(null);
  const [deleteErrorMessage, setDeleteErrorMessage] = useState<string | null>(null);

  async function handleDelete(mode: DeleteFolderMode) {
    if (!folder) {
      setDeleteErrorMessage("This folder is unavailable.");
      return;
    }

    const confirmed =
      mode === "delete_texts"
        ? window.confirm(
            `Delete "${folder.name}" and permanently remove its ${folder.textCount} saved ${folder.textCount === 1 ? "text" : "texts"}? Existing flashcards will stay, but these saved reading snapshots will be deleted.`,
          )
        : window.confirm(
            `Delete "${folder.name}" but keep its ${folder.textCount} saved ${folder.textCount === 1 ? "text" : "texts"} in your library? They will become unfoldered items.`,
          );
    if (!confirmed) {
      return;
    }

    setDeleteErrorMessage(null);
    setPendingDeleteMode(mode);

    try {
      await deleteFolder.mutateAsync({ folderId, mode });
      router.push(routes.library);
    } catch (mutationError) {
      if (mutationError instanceof ApiClientError) {
        setDeleteErrorMessage(mutationError.message);
      } else {
        setDeleteErrorMessage("Something went wrong while deleting this folder.");
      }
    } finally {
      setPendingDeleteMode(null);
    }
  }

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
      <p className="page-copy">
        Delete the folder only to keep its texts in your library as unfoldered items, or delete
        the folder and its saved texts together. Existing flashcards are preserved either way.
      </p>
      <div className="saved-text-page__actions">
        <Link className="button-link button-link--secondary" href={routes.library}>
          Back to Library
        </Link>
        <button
          type="button"
          className="button-link button-link--secondary"
          disabled={deleteFolder.isPending}
          onClick={() => {
            void handleDelete("preserve_texts");
          }}
        >
          {deleteFolder.isPending && pendingDeleteMode === "preserve_texts"
            ? "Deleting folder..."
            : "Delete folder only"}
        </button>
        <button
          type="button"
          className="danger-button"
          disabled={deleteFolder.isPending}
          onClick={() => {
            void handleDelete("delete_texts");
          }}
        >
          {deleteFolder.isPending && pendingDeleteMode === "delete_texts"
            ? "Deleting folder and texts..."
            : "Delete folder and texts"}
        </button>
      </div>
      {deleteErrorMessage ? <p className="auth-form__error">{deleteErrorMessage}</p> : null}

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
