import type { ReactNode } from "react";

type ReaderShellProps = {
  children: ReactNode;
  panel?: ReactNode;
};

function DefaultPanel() {
  return (
    <>
      <p className="reader-shell__eyebrow">Token detail</p>
      <h2 className="reader-shell__title">Paste a passage to begin.</h2>
      <p className="reader-shell__copy">
        Analyze a Japanese passage to open the inline reading view. Once a session is generated,
        this panel shows the selected token&apos;s reading, lemma, definition, and flashcard
        actions alongside the prose.
      </p>
    </>
  );
}

export function ReaderShell({ children, panel }: ReaderShellProps) {
  return (
    <div className="reader-shell">
      <section className="reader-shell__workspace">{children}</section>
      <aside className="reader-shell__panel">{panel ?? <DefaultPanel />}</aside>
    </div>
  );
}
