import type { Metadata } from "next";
import { ButtonLink } from "@/components/ui/button-link";
import { SectionCard } from "@/components/ui/section-card";

export const metadata: Metadata = {
  title: "Kotobuddy | Read your own Japanese text",
  description:
    "Turn pasted Japanese text into a calm, interactive reading and review workflow built for real material.",
};

const workflowSteps = [
  {
    eyebrow: "Step 1",
    title: "Paste the text you actually want to read",
    copy:
      "Bring in a book passage, article excerpt, transcript, or game dialogue instead of waiting for curated content to catch up with your interests.",
  },
  {
    eyebrow: "Step 2",
    title: "Study it in a reader that stays readable",
    copy:
      "Inspect words inline, keep the page feeling like prose, and stop bouncing between separate reader, dictionary, and deck-building tools.",
  },
  {
    eyebrow: "Step 3",
    title: "Keep the parts worth returning to",
    copy:
      "Save pages into folders by source, add useful root words once, and return later with review that stays grounded in the material you chose.",
  },
] as const;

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
      <section className="marketing-band">
        <div className="marketing-band__intro">
          <p className="hero__eyebrow">How it works</p>
          <h2 className="marketing-band__title">
            One workflow from pasted passage to saved study loop.
          </h2>
          <p className="page-copy">
            The value is not raw dictionary access. It is the handoff between
            reading, understanding, saving context, and returning later without
            rebuilding your study session from scratch.
          </p>
        </div>
        <div className="marketing-band__grid">
          {workflowSteps.map((step) => (
            <SectionCard key={step.title} eyebrow={step.eyebrow} title={step.title}>
              <p>{step.copy}</p>
            </SectionCard>
          ))}
        </div>
      </section>
      <section className="marketing-callout">
        <div>
          <p className="hero__eyebrow">Launch pricing</p>
          <h2 className="marketing-callout__title">
            Seven days free, then one focused monthly subscription.
          </h2>
          <p className="page-copy">
            Kotobuddy is priced to replace a fragmented workflow, not to hide
            the product behind a maze of tiers. Start with the trial, then keep
            going for $4.99/month if the reader earns its place in your study routine.
          </p>
        </div>
        <div className="hero__actions">
          <ButtonLink href="/pricing">View pricing</ButtonLink>
          <ButtonLink href="/register" variant="secondary">
            Start your trial
          </ButtonLink>
        </div>
      </section>
    </main>
  );
}
