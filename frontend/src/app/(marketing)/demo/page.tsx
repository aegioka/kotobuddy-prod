import type { Metadata } from "next";

import { ButtonLink } from "@/components/ui/button-link";
import { SectionCard } from "@/components/ui/section-card";

export const metadata: Metadata = {
  title: "Walkthrough | Kotobuddy",
  description:
    "See the Kotobuddy flow from pasted Japanese text to token detail, saved texts, and review.",
};

const stages = [
  {
    title: "Paste a real passage",
    body:
      "Bring in a paragraph from a novel, article, transcript, or chat thread instead of waiting for someone else to curate the material for you.",
  },
  {
    title: "Generate a readable study surface",
    body:
      "Kotobuddy analyzes the text and returns a reader that still feels like prose, with token selection handled inline instead of as clunky control buttons.",
  },
  {
    title: "Inspect words without leaving the page",
    body:
      "Open token detail for readings, lemmas, definitions, and study actions while keeping the surrounding sentence visible.",
  },
  {
    title: "Save the passage and keep going",
    body:
      "File pages into folders that match the source you are reading so a book or series becomes a growing archive instead of a pile of one-off snippets.",
  },
  {
    title: "Review only the words worth revisiting",
    body:
      "Add root-word flashcards once, avoid duplicate conjugation clutter, and return later through a calm spaced-repetition session.",
  },
] as const;

export default function DemoPage() {
  return (
    <main className="page-shell marketing-page">
      <section className="marketing-page__hero">
        <p className="hero__eyebrow">Walkthrough</p>
        <h1 className="marketing-page__title">From pasted page to repeatable study loop.</h1>
        <p className="page-copy marketing-page__copy">
          This is the value chain Kotobuddy is selling: your own text becomes a
          reader, then a saved source, then a review habit.
        </p>
      </section>

      <section className="walkthrough-grid">
        {stages.map((stage, index) => (
          <SectionCard key={stage.title} eyebrow={`Stage 0${index + 1}`} title={stage.title}>
            <p>{stage.body}</p>
          </SectionCard>
        ))}
      </section>

      <section className="marketing-callout">
        <div>
          <p className="hero__eyebrow">Try the flow</p>
          <h2 className="marketing-callout__title">The product starts after signup and trial start.</h2>
          <p className="page-copy">
            The walkthrough is public. The actual reader, library, and review
            workflow begin only once you create an account and start the trial.
          </p>
        </div>
        <div className="hero__actions">
          <ButtonLink href="/register">Start your trial</ButtonLink>
          <ButtonLink href="/pricing" variant="secondary">
            Check pricing
          </ButtonLink>
        </div>
      </section>
    </main>
  );
}
