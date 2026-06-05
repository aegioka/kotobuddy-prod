import { ReaderShell } from "@/components/reader/reader-shell";
import { ButtonLink } from "@/components/ui/button-link";

export default function ReaderInputPage() {
  return (
    <main>
      <p className="app-shell__eyebrow">Reader</p>
      <h1>Bring in the passage you actually want to read.</h1>
      <p className="page-copy">
        The first implementation slice will wire this textarea to the language
        engine and return an interactive study session.
      </p>
      <ReaderShell>
        <label htmlFor="reader-input">Japanese text</label>
        <textarea
          className="reader-input"
          id="reader-input"
          placeholder="Paste Japanese text to begin."
          rows={12}
        />
        <div className="hero__actions">
          <ButtonLink href="/reader/pending">Analyze text</ButtonLink>
        </div>
      </ReaderShell>
    </main>
  );
}
