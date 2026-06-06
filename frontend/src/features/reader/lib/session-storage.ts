import type { ReaderAnalysis } from "@/features/reader/types";

function getStorageKey(sessionId: string) {
  return `reader-session:${sessionId}`;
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
