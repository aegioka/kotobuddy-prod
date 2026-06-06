"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ReaderShell } from "@/components/reader/reader-shell";
import { useCreateFolder, useCreateSavedText, useFolders } from "@/features/library/hooks/use-library";
import { ReaderInlineProse } from "@/features/reader/components/reader-inline-prose";
import {
  loadReaderSession,
  loadSelectedTokenId,
  saveSelectedTokenId,
} from "@/features/reader/lib/session-storage";
import type { SavedText } from "@/features/library/types";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

const CREATE_FOLDER_OPTION = "__create_new_folder__";

export function ReaderSessionView({
  sessionId,
}: {
  sessionId: string;
}) {
  const session = useMemo(() => loadReaderSession(sessionId), [sessionId]);
  const createSavedText = useCreateSavedText();
  const createFolder = useCreateFolder();
  const foldersQuery = useFolders();
  const [storedSelectedTokenId, setStoredSelectedTokenId] = useState<string | null>(() =>
    loadSelectedTokenId(sessionId),
  );
  const [saveTitle, setSaveTitle] = useState("");
  const [selectedFolderId, setSelectedFolderId] = useState("");
  const [newFolderName, setNewFolderName] = useState("");
  const [saveErrorMessage, setSaveErrorMessage] = useState<string | null>(null);
  const [savedText, setSavedText] = useState<SavedText | null>(null);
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

  async function handleSaveText() {
    if (!session) {
      setSaveErrorMessage("Only analyzed text can be saved.");
      return;
    }

    if (!saveTitle.trim()) {
      setSaveErrorMessage("Give this text a title before saving it.");
      return;
    }

    setSaveErrorMessage(null);

    try {
      let folderId: string | null | undefined = null;
      if (selectedFolderId === CREATE_FOLDER_OPTION) {
        if (!newFolderName.trim()) {
          setSaveErrorMessage("Give the new folder a name before saving.");
          return;
        }

        const createdFolder = await createFolder.mutateAsync({
          name: newFolderName.trim(),
        });
        folderId = createdFolder.id;
      } else if (selectedFolderId) {
        folderId = selectedFolderId;
      }

      const createdText = await createSavedText.mutateAsync({
        title: saveTitle.trim(),
        text: session.text,
        folderId,
        tokens: session.tokens.map((token) => ({
          surface: token.surface,
          lemma: token.lemma,
          reading: token.reading,
          partOfSpeech: token.partOfSpeech,
          definition: token.definition,
          startIndex: token.startIndex,
          endIndex: token.endIndex,
        })),
      });
      setSavedText(createdText);
    } catch (error) {
      if (error instanceof ApiClientError) {
        setSaveErrorMessage(error.message);
        return;
      }

      setSaveErrorMessage("Something went wrong while saving this text.");
    }
  }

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
      <p className="page-copy">Session ID: {session.sessionId}</p>
      <section className="reader-save-panel">
        <div>
          <p className="reader-shell__eyebrow">Save to Library</p>
          <h2>Keep this analyzed passage as a reusable study text.</h2>
          <p className="page-copy">
            Saved texts reopen from the stored analysis snapshot instead of forcing you to run the
            parser again.
          </p>
        </div>
        <div className="reader-save-panel__form">
          <label className="reader-save-panel__label" htmlFor="save-text-title">
            Library title
          </label>
          <input
            id="save-text-title"
            className="auth-input"
            disabled={createSavedText.isPending || Boolean(savedText)}
            maxLength={160}
            placeholder="Norwegian Wood - Page 14"
            value={saveTitle}
            onChange={(event) => setSaveTitle(event.target.value)}
          />
          <label className="reader-save-panel__label" htmlFor="save-text-folder">
            Folder
          </label>
          <select
            id="save-text-folder"
            className="auth-input"
            disabled={createSavedText.isPending || createFolder.isPending || Boolean(savedText)}
            value={selectedFolderId}
            onChange={(event) => setSelectedFolderId(event.target.value)}
          >
            <option value="">No folder yet</option>
            {foldersQuery.data?.items.map((folder) => (
              <option key={folder.id} value={folder.id}>
                {folder.name}
              </option>
            ))}
            <option value={CREATE_FOLDER_OPTION}>Create a new folder inline</option>
          </select>
          {selectedFolderId === CREATE_FOLDER_OPTION ? (
            <input
              className="auth-input"
              disabled={createSavedText.isPending || createFolder.isPending || Boolean(savedText)}
              maxLength={120}
              placeholder="Norwegian Wood"
              value={newFolderName}
              onChange={(event) => setNewFolderName(event.target.value)}
            />
          ) : null}
          {foldersQuery.data?.items.length === 0 ? (
            <p className="reader-token-detail__note">
              No folders yet. Save this text unfoldered or create the first folder inline here.
            </p>
          ) : null}
          {saveErrorMessage ? <p className="auth-form__error">{saveErrorMessage}</p> : null}
          {savedText ? (
            <p className="auth-form__success">
              Saved as <strong>{savedText.title}</strong>. You can now find it in your Library.
            </p>
          ) : null}
          <div className="reader-save-panel__actions">
            <button
              type="button"
              className="auth-submit"
              disabled={
                createSavedText.isPending || createFolder.isPending || Boolean(savedText)
              }
              onClick={handleSaveText}
            >
              {createSavedText.isPending || createFolder.isPending
                ? "Saving..."
                : savedText
                  ? "Saved"
                  : "Save text"}
            </button>
            <Link className="button-link button-link--secondary" href={routes.library}>
              View Library
            </Link>
          </div>
        </div>
      </section>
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
