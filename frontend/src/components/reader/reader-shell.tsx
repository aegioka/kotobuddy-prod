import type { ReactNode } from "react";

type ReaderShellProps = {
  children: ReactNode;
};

export function ReaderShell({ children }: ReaderShellProps) {
  return (
    <div className="reader-shell">
      <section className="reader-shell__workspace">{children}</section>
      <aside className="reader-shell__panel">
        <p className="reader-shell__eyebrow">Token detail</p>
        <h2 className="reader-shell__title">Ready for analysis</h2>
        <p className="reader-shell__copy">
          The interactive token panel will live here once the parsing pipeline is
          wired in. For now, this preserves the two-column reading layout from
          the UX spec.
        </p>
      </aside>
    </div>
  );
}
