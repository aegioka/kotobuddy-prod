---
name: Kotobuddy
status: final
sources:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
updated: 2026-06-05
---

# Kotobuddy — Experience Spine

`DESIGN.md` is the visual identity contract. This spine owns how Kotobuddy works: surfaces, states, interactions, journeys, and accessibility behavior.

## Foundation

Responsive web application with a desktop-primary study experience and mobile-capable fallback. The reader, library, review, and billing-gated application all live on the web. The design-token reference is [DESIGN.md](./DESIGN.md); surfaces should use `{colors.surface-paper}`, `{colors.surface-panel}`, `{typography.reader-japanese}`, and `{components.reader-token-active}` where relevant.

The product has three major experience layers:
- public acquisition surfaces
- authenticated account and billing surfaces
- core study workflow surfaces

The center of gravity is still the Reader. The Dashboard exists to route users back into that study workflow, not to become a parallel productivity operating system.

## Information Architecture

| Surface | Reached from | Purpose |
|---|---|---|
| Landing | Direct visit | Explain the product, show the "paste any Japanese text" promise, route to pricing or signup |
| Pricing | Landing nav / CTA | Explain trial, subscription, and gated access model |
| Demo / Walkthrough | Landing | Show the Reader workflow and the value chain from pasted text to saved review |
| Login | Landing / auth gate | Existing account entry |
| Register | Landing / pricing | New account entry |
| Forgot password | Login | Recover local account access |
| Reset password | Email token | Set new password |
| Dashboard | Post-login / app open | Resume study: Reader, review, library, billing state |
| Reader input | Dashboard / nav | Paste text and generate analysis |
| Reader session | Reader input / saved text reopen | Study one analyzed text with token interaction |
| Library | Dashboard / nav | Browse saved texts and folders |
| Folder detail | Library | View texts grouped under one source such as a book |
| Saved text detail | Library / folder | Reopen one saved analyzed text |
| Flashcards | Dashboard / nav | Browse saved study items |
| Review | Dashboard / nav | Study due cards using the scheduler |
| Account settings | Dashboard / nav | Account profile and auth-related settings |
| Billing settings | Dashboard / nav | Subscription status, checkout, customer portal |
| Subscription required | Guard redirect | Explain why access is blocked and route to billing |

Primary authenticated navigation: Dashboard, Reader, Library, Flashcards, Review, Settings. Marketing and app shells are separate. Modal stacks stay one level deep.

## Voice and Tone

Microcopy should sound calm, literate, and competent.

| Do | Don't |
|---|---|
| "Paste Japanese text to begin." | "Drop your content and let the AI magic happen!" |
| "Already in your study list." | "You already added this one!!!" |
| "Your trial has ended. Resume access from Billing." | "Upgrade now to unlock everything" |
| "Couldn’t analyze this text right now." | "Oops! Something went wrong :(" |
| "Saved to Norwegian Wood." | "Success! File organized!" |

Rules:
- No streak language
- No manipulative urgency
- No exaggerated AI framing in v1
- No patronizing beginner-teacher tone
- Billing copy should be straightforward and respectful

## Component Patterns

| Component | Use | Behavioral rules |
|---|---|---|
| Reader input panel | Reader input | Paste field + generate action. Supports a title field only when saving, not before first analysis. |
| Reader token | Reader session | Inline interactive text element. Hover/focus reveals affordance; click selects token and opens detail. |
| Token detail panel | Reader session | Shows surface form, lemma, reading, part of speech, definition, source context, and Add to Flashcards action. |
| Add to Flashcards button | Reader session | Disabled or greyed when the normalized lemma already exists in the user’s deck. |
| Save Text action | Reader session | Opens lightweight save flow with title and optional Folder selection. |
| Folder card | Library | Represents a user-created grouping such as a book or transcript collection. |
| Saved text row | Library / folder | Opens text detail or directly resumes reader experience. |
| Review card | Review | Front/back or reveal-based card interaction with Again, Hard, Good, Easy actions. |
| Billing gate callout | Subscription required / settings | Explains entitlement state and routes to checkout or customer portal. |
| Dashboard action card | Dashboard | Routes users into Reader, due Review, Library, or Billing. Cards summarize status but are not analytical widgets. |

## State Patterns

| State | Surface | Treatment |
|---|---|---|
| Cold app open | Dashboard | Show status modules and next-action surfaces with skeletons where needed. |
| No saved texts | Library | Explain the Library and route to Reader. |
| No folders | Library | Allow browsing all saved texts and present folder creation only when useful. |
| No due cards | Review | Show completion state and route back to Reader or Flashcards. |
| Analysis loading | Reader input | Single clear progress state; disable duplicate submissions. |
| Analysis failure | Reader input | Keep pasted text intact and present retry-friendly error copy. |
| Token selected | Reader session | Highlight selected token using `{components.reader-token-active.background}` and open detail panel. |
| Duplicate flashcard | Reader session | Show disabled Add action plus "Already in your study list." |
| Trial active | Dashboard / billing | Show lightweight status confirmation, not a nag banner. |
| Subscription inactive | Guarded app routes | Redirect to Subscription required surface with recovery path to Billing. |
| Offline or degraded network | Reader / review | Keep the UI clear about blocked server actions; do not pretend saves completed if they did not. |

## Interaction Primitives

- Click or tap to select tokens; no drag-to-select interaction in v1.
- Keyboard navigation should work for nav, dialogs, review actions, and token-panel controls.
- Hover is additive, never required.
- Review actions should be reachable by both pointer and keyboard.
- Folder assignment uses simple selection from a compact menu or dialog, not a complex tree browser.
- Search and filter in Library and Flashcards should be lightweight and text-first.

Banned:
- giant animated token buttons
- nested drawers and stacked modal flows
- long blocking onboarding tours before first Reader use
- cluttered dashboard metric boards
- hidden gesture-only interaction

## Accessibility Floor

- Reader tokens must be keyboard-focusable in a sensible reading order when interactive.
- The selected token state and detail panel must be announced clearly to screen readers.
- All critical actions must have text labels, not icon-only ambiguity.
- Datetimes, trial states, and billing states must be human-readable and not color-dependent.
- Typography scales from `{typography.body}` and `{typography.reader-japanese}` must remain readable on mobile and at larger browser zoom settings.
- The review flow must remain operable without hover and without motion-dependent cues.
- Error, entitlement, and duplicate-card states must be conveyed through text in addition to styling.

## Responsive & Platform

| Breakpoint | Behavior |
|---|---|
| `>= 1200px` | Reader can support a strong two-column composition: text left, detail panel right. Dashboard can show multiple action cards with comfortable spacing. |
| `768px–1199px` | Reader may collapse to main text plus a side or slide-over detail panel. Dashboard becomes simpler and more vertical. |
| `< 768px` | Reader stacks vertically; token detail becomes bottom sheet or full-width section. Library and review remain fully usable, but desktop remains the preferred study surface. |

The product is not a native mobile app in v1. Mobile web should work for continuity, but the best reading and review posture should still feel intentionally desktop-centered.

## Inspiration & Anti-patterns

- **Lifted from Satori Reader:** calm reading-first posture, precise vocabulary inspection, "already in study list" behavior, and the feeling that text is something to study rather than merely parse.
- **Lifted from modern SaaS dashboards:** clear auth, settings, billing, and account-management routes, but only where needed.
- **Rejected from the prototype:** every token as a bulky button, tight UI-to-database coupling, and terminal-driven interaction density.
- **Rejected from Duolingo-like products:** streak framing, mascots, over-celebration, and addiction mechanics.
- **Rejected from generic AI SaaS:** chat-first workflows, oversized prompt boxes as the primary product metaphor, and vague "ask AI anything" positioning in v1.

## Key Flows

### Flow 1 — First paid-value moment (Alex, early-intermediate learner, evening reading session)

1. Alex lands on Kotobuddy from the marketing page and reads the walkthrough showing pasted Japanese text becoming an interactive study surface.
2. Alex creates an account and starts the Trial.
3. After login, the Dashboard appears with a clear route into the Reader.
4. Alex opens Reader, pastes a Japanese paragraph copied from a book passage, and clicks Generate.
5. The system analyzes the text and loads the Reader session.
6. Alex clicks a difficult word inline. The token is highlighted and the detail panel opens.
7. Alex sees reading, lemma, part of speech, and a learner-friendly definition.
8. Alex adds the word to Flashcards and saves the text into a Folder for that book.
9. **Climax:** Alex experiences the exact value promise: self-chosen Japanese text became readable, saveable, and study-ready in one place.

Failure path:
- If analysis fails, the pasted text stays in place, the system explains the issue clearly, and Alex can retry without losing input.

### Flow 2 — Continuing a source over time (Alex, reading one page a day from Norwegian Wood)

1. Alex signs in and lands on Dashboard.
2. Dashboard shows the Library as an available continuation point.
3. Alex opens Library and sees a Folder called "Norwegian Wood."
4. Alex opens the Folder and sees previously saved pages plus an action to add another text through the Reader.
5. Alex opens yesterday’s saved page for quick reference, then returns to Reader to paste today’s page.
6. After analysis, Alex saves the new page into the same Folder.
7. **Climax:** The product now feels like an accumulating personal reading archive rather than a one-off lookup tool.

Failure path:
- If the Folder does not exist yet, the save flow allows Alex to create it inline without leaving the reading context.

### Flow 3 — Study loop from reading to review (Alex, next morning recall session)

1. Alex signs in and lands on Dashboard.
2. Dashboard shows due review count and a direct path into Review.
3. Alex opens Review and sees one card at a time in a calm, focused card layout.
4. Alex attempts recall, reveals the answer, and chooses Again, Hard, Good, or Easy.
5. The scheduler updates the card and advances to the next due item.
6. When there are no more due cards, the completion state offers a return to Reader or Flashcards.
7. **Climax:** Vocabulary mined from meaningful reading becomes a coherent retention loop instead of forgotten lookups.

Failure path:
- If there are no due cards, the empty-complete state should feel satisfying and route Alex back toward fresh reading rather than dead-ending.
