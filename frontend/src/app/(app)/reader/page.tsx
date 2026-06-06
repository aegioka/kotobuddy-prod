import { ReaderShell } from "@/components/reader/reader-shell";
import { ReaderAnalyzeForm } from "@/features/reader/components/reader-analyze-form";

export default function ReaderInputPage() {
  return (
    <main>
      <p className="app-shell__eyebrow">Reader</p>
      <h1>Bring in the passage you actually want to read.</h1>
      <p className="page-copy">
        Paste a Japanese passage and generate the first study-ready session without leaving the authenticated workspace.
      </p>
      <ReaderShell>
        <ReaderAnalyzeForm />
      </ReaderShell>
    </main>
  );
}
