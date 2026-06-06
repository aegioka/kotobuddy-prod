import type { ReaderAnalysis } from "@/features/reader/types";

function getStorageKey(sessionId: string) {
  return `reader-session:${sessionId}`;
}

function getSelectedTokenKey(sessionId: string) {
  return `reader-selected-token:${sessionId}`;
}

export function saveReaderSession(session: ReaderAnalysis) {
  if (typeof window === "undefined") {
    return;
  }

  window.sessionStorage.setItem(
    getStorageKey(session.sessionId),
    JSON.stringify(session),
  );
}

export function loadReaderSession(sessionId: string): ReaderAnalysis | null {
  if (typeof window === "undefined") {
    return null;
  }

  const raw = window.sessionStorage.getItem(getStorageKey(sessionId));
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw) as ReaderAnalysis;
  } catch {
    return null;
  }
}

export function saveSelectedTokenId(sessionId: string, tokenId: string | null) {
  if (typeof window === "undefined") {
    return;
  }

  const storageKey = getSelectedTokenKey(sessionId);
  if (!tokenId) {
    window.sessionStorage.removeItem(storageKey);
    return;
  }

  window.sessionStorage.setItem(storageKey, tokenId);
}

export function loadSelectedTokenId(sessionId: string): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return window.sessionStorage.getItem(getSelectedTokenKey(sessionId));
}
