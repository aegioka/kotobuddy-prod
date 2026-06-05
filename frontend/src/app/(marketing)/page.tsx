import { ButtonLink } from "@/components/ui/button-link";
import { SectionCard } from "@/components/ui/section-card";

export default function LandingPage() {
  return (
    <main className="page-shell hero">
      <section className="hero__grid">
        <div>
          <p className="hero__eyebrow">Japanese reading, your text, your workflow</p>
          <h1 className="hero__title">
            Turn any Japanese passage into a focused study surface.
          </h1>
          <p className="hero__copy">
            Kotobuddy is built for learners who already live in real material:
            novels, essays, visual novels, game dialogue, and saved snippets that
            deserve more than a dictionary popup.
          </p>
          <div className="hero__actions">
            <ButtonLink href="/register">Start your trial</ButtonLink>
            <ButtonLink href="/demo" variant="secondary">
              See the walkthrough
            </ButtonLink>
          </div>
        </div>
        <SectionCard eyebrow="Reader preview" title="A calmer path from input to study">
          <p>
            Paste text once. Analyze it once. Read with inline token detail,
            collect root-word flashcards without duplicates, and file texts into
            folders that match the books you are actually reading.
          </p>
          <ul className="marketing-list">
            <li>Interactive reading without clunky token-button UI</li>
            <li>Folders for book-by-book study continuity</li>
            <li>Review built around root-word flashcards, not deck busywork</li>
          </ul>
        </SectionCard>
      </section>
      <section className="marketing-grid">
        <SectionCard eyebrow="For immersion learners" title="Bring your own content">
          <p>
            Kotobuddy is designed around pasted Japanese text instead of a fixed
            content catalog, so your learning can stay anchored to the material
            you already care about.
          </p>
        </SectionCard>
        <SectionCard eyebrow="For continuity" title="Save texts like a real library">
          <p>
            Keep chapters, pages, and excerpts together in one place so your
            study history starts to feel like a reading practice instead of a
            pile of disconnected lookups.
          </p>
        </SectionCard>
        <SectionCard eyebrow="For retention" title="Study only what deserves it">
          <p>
            Add normalized vocabulary to your review flow without duplicating the
            same root word across every conjugated form you encounter.
          </p>
        </SectionCard>
      </section>
    </main>
  );
}
