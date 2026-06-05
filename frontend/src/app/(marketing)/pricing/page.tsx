import type { Metadata } from "next";

import { ButtonLink } from "@/components/ui/button-link";
import { SectionCard } from "@/components/ui/section-card";

export const metadata: Metadata = {
  title: "Pricing | Kotobuddy",
  description:
    "See Kotobuddy's seven-day trial, monthly subscription, and what the paid workflow unlocks.",
};

const included = [
  "Interactive reader for pasted Japanese text",
  "Saved text library with one-level folders",
  "Root-word flashcards without duplicate clutter",
  "Review sessions built from your real reading",
] as const;

const notIncluded = [
  "A permanent free study tier",
  "Gamified streak systems or curriculum tracks",
  "A generic dictionary utility without signup",
] as const;

export default function PricingPage() {
  return (
    <main className="page-shell marketing-page">
      <section className="marketing-page__hero">
        <p className="hero__eyebrow">Pricing</p>
        <h1 className="marketing-page__title">A single subscription for the actual study workflow.</h1>
        <p className="page-copy marketing-page__copy">
          Start with a seven-day free trial. After that, Kotobuddy stays available
          for $4.99/month if it earns a place in your Japanese routine.
        </p>
      </section>

      <section className="pricing-grid">
        <SectionCard eyebrow="Launch plan" title="$4.99 / month after trial">
          <p>
            The paywall protects the full reader, library, flashcard, and review
            workflow. Marketing pages stay public so you can decide whether the
            product fits before creating an account.
          </p>
          <ul className="marketing-list">
            {included.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <div className="hero__actions">
            <ButtonLink href="/register">Start your trial</ButtonLink>
            <ButtonLink href="/demo" variant="secondary">
              See the walkthrough
            </ButtonLink>
          </div>
        </SectionCard>
        <SectionCard eyebrow="What this is not" title="A focused tool, not an everything app">
          <p>
            Kotobuddy is for learners who already have Japanese text they want to
            work through. It is deliberately not a broad free-for-all utility surface.
          </p>
          <ul className="marketing-list">
            {notIncluded.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </SectionCard>
      </section>

      <section className="marketing-callout">
        <div>
          <p className="hero__eyebrow">Billing posture</p>
          <h2 className="marketing-callout__title">Clear trial, clear subscription, no manipulative lock tricks.</h2>
          <p className="page-copy">
            Trial access is meant to get you to the reader quickly. If the product
            helps, you keep it. If it does not, you stop. That simplicity is part
            of the value proposition.
          </p>
        </div>
        <ButtonLink href="/register">Create account</ButtonLink>
      </section>
    </main>
  );
}
