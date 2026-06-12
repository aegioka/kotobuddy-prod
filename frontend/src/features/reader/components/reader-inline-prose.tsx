"use client";

import type { ReaderAnalysis, ReaderToken } from "@/features/reader/types";

export function getReaderTokenElementId(tokenId: string) {
  return `reader-token-${tokenId}`;
}

type ReaderInlineProseProps = {
  session: ReaderAnalysis;
  selectedTokenId: string | null;
  onSelectToken: (tokenId: string) => void;
};

type ReaderSegment =
  | {
      type: "text";
      value: string;
      key: string;
    }
  | {
      type: "token";
      token: ReaderToken;
      key: string;
    };

function buildSegments(session: ReaderAnalysis): ReaderSegment[] {
  const segments: ReaderSegment[] = [];
  let cursor = 0;

  for (const token of session.tokens) {
    if (token.startIndex > cursor) {
      segments.push({
        type: "text",
        value: session.text.slice(cursor, token.startIndex),
        key: `text-${cursor}-${token.startIndex}`,
      });
    }

    segments.push({
      type: "token",
      token,
      key: token.id,
    });

    cursor = token.endIndex;
  }

  if (cursor < session.text.length) {
    segments.push({
      type: "text",
      value: session.text.slice(cursor),
      key: `text-${cursor}-${session.text.length}`,
    });
  }

  return segments;
}

export function ReaderInlineProse({
  session,
  selectedTokenId,
  onSelectToken,
}: ReaderInlineProseProps) {
  const segments = buildSegments(session);

  return (
    <div className="reader-prose" lang="ja">
      {segments.map((segment) =>
        segment.type === "text" ? (
          <span key={segment.key}>{segment.value}</span>
        ) : (
          <button
            key={segment.key}
            id={getReaderTokenElementId(segment.token.id)}
            type="button"
            className={
              segment.token.id === selectedTokenId
                ? "reader-inline-token reader-inline-token--selected"
                : "reader-inline-token"
            }
            aria-pressed={segment.token.id === selectedTokenId}
            onPointerDown={() => onSelectToken(segment.token.id)}
            onClick={() => onSelectToken(segment.token.id)}
            onFocus={() => onSelectToken(segment.token.id)}
          >
            {segment.token.surface}
          </button>
        ),
      )}
    </div>
  );
}
