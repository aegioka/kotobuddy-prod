---
title: Kotobuddy
status: draft
created: 2026-06-05
updated: 2026-06-05
---

# PRD: Kotobuddy
*Working title — confirm.*

## 0. Document Purpose
This PRD defines the launch-oriented v1 product for Kotobuddy, a public SaaS business for Japanese learners. It is intended to guide product, UX, architecture, and implementation decisions for a solo-founder build targeting early paid adoption. Terms are standardized in the Glossary, features are grouped with globally numbered functional requirements, and unresolved decisions are tracked explicitly in Open Questions rather than left implicit.

## 1. Vision
Kotobuddy is a Japanese-learning SaaS that turns arbitrary Japanese text into an interactive reading experience built for learners, not linguists. A user pastes in real Japanese content they care about, gets back a clean reading interface with inline word interaction, saves useful vocabulary into spaced-repetition flashcards, and builds a personal library of study material grounded in their own interests.

The product exists to close a workflow gap that current tools only partially cover. Curated readers help with guided practice, dictionary tools help with isolated lookups, import-friendly readers help with some content workflows, and flashcard tools help with review, but learners still stitch together multiple apps to study real content they actually want to read. Kotobuddy aims to become the focused web SaaS that makes self-selected Japanese text readable, reviewable, and worth paying for.

## 2. Target User

### 2.1 Jobs To Be Done
- Turn real Japanese content I already want to read into something I can actually study.
- Reduce the friction of bouncing between reader, dictionary, and flashcard tools.
- Save useful vocabulary in context instead of building decks from scratch.
- Build reading fluency through repeated exposure to meaningful input.
- Get value quickly enough from the product that paying a low monthly subscription feels easier than maintaining a fragmented workflow.

### 2.2 Non-Users (v1)
- Absolute beginners who still need heavily guided, curriculum-first instruction.
- Users primarily seeking kanji-first drills, handwriting practice, or gamified daily streak mechanics.
- Learners wanting a multi-language platform in v1.
- Institutions, teachers, and teams needing multi-seat or classroom workflows in v1.

### 2.3 Key User Journeys
- **UJ-1. Alex turns a Kindle passage into a study session.**
  - **Persona + context:** Alex is an early-intermediate Japanese learner who can recognize a fair amount of vocabulary but still struggles to read native material without constant tool-switching.
  - **Entry state:** Alex is authenticated, has an Active Entitlement, and arrives at the Reader with Japanese text copied from a book, article, transcript, or message thread.
  - **Path:** Alex pastes Japanese text into the Reader, submits it for analysis, receives a natural-looking interactive reading view, clicks unfamiliar Tokens inline, and reviews learner-friendly definitions and readings in the detail panel.
  - **Climax:** Alex can read and study real Japanese text without leaving the product or reconstructing the content in several other tools.
  - **Resolution:** Alex saves the Text to the Library and adds selected vocabulary to Flashcards for later review.

- **UJ-2. Alex converts reading friction into ongoing review.**
  - **Persona + context:** After several reading sessions, Alex wants a practical way to retain the most useful vocabulary encountered in personally meaningful material.
  - **Entry state:** Alex is authenticated, entitled, and has previously saved Flashcards from the Reader.
  - **Path:** Alex opens the Review surface, loads Due Flashcards, rates recall using standard SRS responses, and the Scheduler updates future review timing.
  - **Climax:** Vocabulary discovered while reading turns into a consistent review loop instead of forgotten one-off lookups.
  - **Resolution:** Alex leaves the session with fewer Due Flashcards and a stronger reason to keep using Kotobuddy as an integrated workflow.

## 3. Glossary
- **Account** — A registered user identity that can authenticate into Kotobuddy through email/password or Google OAuth.
- **Active Entitlement** — A valid access state where the user is either in a free Trial or has an active paid Subscription whose access period has not expired.
- **Dashboard** — The authenticated home surface users see after login, used to navigate to core v1 study workflows and account surfaces.
- **Flashcard** — A reviewable vocabulary item created from a Token within a Text and scheduled by the SRS system.
- **Folder** — A user-owned organizational container used to group related saved Texts, such as pages or excerpts from the same book.
- **Japanese Language Engine** — The backend service layer that analyzes Japanese text, normalizes tokens, performs dictionary lookup, and prepares learner-friendly response data.
- **Library** — The user-owned collection of saved Texts and their preserved analysis results.
- **Reader** — The flagship product surface where a user pastes Japanese text and studies the analyzed result interactively.
- **Scheduler** — The spaced repetition component that calculates review timing and updates Flashcard state after each review.
- **Subscription** — The Stripe-managed billing relationship that governs ongoing paid access after the Trial ends.
- **Text** — A user-provided Japanese content item that can be analyzed, displayed in the Reader, and optionally saved to the Library.
- **Token** — A clickable Japanese word or unit rendered inline in the Reader with associated reading, lemma, part of speech, and definition metadata.
- **Trial** — The initial seven-day access period before paid recurring billing begins.

## 4. Features

### 4.1 Public SaaS Access and Monetization
**Description:** Kotobuddy is a public web SaaS with authenticated access, self-serve onboarding, and backend-enforced entitlement checks. Users can register, log in, start a Trial, convert to a paid Subscription, and manage billing through Stripe. Real product functionality begins only after signup and Trial start; unauthenticated or non-entitled visitors can see marketing and account entry surfaces, but cannot use the Reader, Library, or Review product surfaces. The public site should also explain the product clearly enough to motivate Trial starts through a walkthrough or demo-oriented presentation. Realizes UJ-1, UJ-2.

**Functional Requirements:**

#### FR-1: Account registration and login

A visitor can create an Account and authenticate using email/password and Google OAuth to gain access to Kotobuddy.

**Consequences (testable):**
- The public site includes a clear explanation of the Reader workflow and at least one walkthrough or demo-oriented presentation of product value.
- The system supports email/password registration and login flows.
- The system supports Google OAuth sign-in.
- Authenticated sessions are server-managed and delivered through secure HttpOnly cookies.

#### FR-2: Password recovery for local accounts

An Account using email/password authentication can recover access through a password reset flow without requiring manual founder intervention.

**Consequences (testable):**
- The system provides a forgot-password entry flow for email/password Accounts.
- Password reset tokens are single-use, time-limited, and invalidated after successful reset.
- Google OAuth Accounts are not routed through local password reset unless a local password was separately created for that Account.

#### FR-3: Backend-enforced entitlement gating

An authenticated Account can access protected product functionality only when it has an Active Entitlement. Realizes UJ-1, UJ-2.

**Consequences (testable):**
- Protected API routes reject requests from unauthenticated users.
- Protected product routes reject requests from Accounts without an Active Entitlement.
- Entitlement checks are performed on the backend, not only in the frontend UI.

#### FR-4: Stripe-managed trial and subscription lifecycle

A user can start a seven-day Trial, convert into a recurring monthly Subscription, and manage billing through Stripe-hosted flows.

**Consequences (testable):**
- The system creates Stripe Checkout sessions for subscription signup.
- The system treats `trialing` and `active` subscription states as eligible for access.
- Stripe webhooks update local subscription status idempotently.
- The system offers a Stripe Customer Portal session for billing management.

### 4.2 Interactive Japanese Reader
**Description:** The Reader is the center of the product. A user pastes arbitrary Japanese text, submits it for analysis, and receives a natural reading surface where Tokens are subtly interactive rather than presented as bulky controls. Selecting a Token reveals learner-friendly lexical information and a fast path to Flashcard creation. Realizes UJ-1.

**Functional Requirements:**

#### FR-5: Japanese text analysis

An entitled user can submit Japanese Text to the Reader and receive structured analysis from the Japanese Language Engine. Realizes UJ-1.

**Consequences (testable):**
- The system accepts Japanese text input up to a defined maximum length.
- The system returns tokenized output with surface form, lemma, reading, part of speech, and learner-friendly definition data.
- The system uses a Japanese parser approach that preserves or improves the prototype's learner-friendly output characteristics. [ASSUMPTION: Fugashi with IPADic remains the initial v1 parser choice.]

#### FR-6: Natural interactive reading surface

An entitled user can study analyzed Text through a clean reading UI where Tokens are clickable inline without breaking reading flow. Realizes UJ-1.

**Consequences (testable):**
- The Reader renders Japanese text in natural visual flow rather than as button-per-token controls.
- Clicking or selecting a Token highlights it and opens a detail panel or contextual popover.
- The UI exposes loading, empty, and error states for analysis requests.

#### FR-7: Learner-friendly token detail

An entitled user can inspect a Token and see practical lexical information suited to study use rather than raw dictionary dumps. Realizes UJ-1.

**Consequences (testable):**
- Token detail includes surface form, lemma, reading, part of speech, and at least one learner-friendly definition.
- Repeated lookups within the same Text reuse internal lookup results where possible.
- The frontend response omits unnecessary verbose dictionary payloads.

### 4.3 Saved Text Library
**Description:** Users can preserve analyzed Texts in a personal Library so useful reading material becomes a durable study asset rather than a one-time lookup session. Saved Texts retain stable analysis data to improve speed and continuity when reopened. The Library also supports lightweight organization through user-owned Folders so related passages can be grouped together. Realizes UJ-1.

**Functional Requirements:**

#### FR-8: Save analyzed Text to the Library

An entitled user can save an analyzed Text with a title into the Library. Realizes UJ-1.

**Consequences (testable):**
- A user can save a Text only after analysis succeeds.
- The system stores the Text together with the analysis data needed to reopen it without forced re-analysis.
- Saved Texts are associated with the owning user ID.
- A saved Text can optionally be assigned to a Folder at save time or after saving.

#### FR-9: Browse and reopen saved Texts

An entitled user can view a list of saved Texts and reopen any Text they own. Realizes UJ-1.

**Consequences (testable):**
- The Library displays saved Text metadata including title and timestamps.
- The Library supports one-level user-owned Folders for grouping related Texts such as pages from the same book.
- Reopening a saved Text restores its interactive reading experience.
- A user cannot access another user's saved Text by direct ID access.

#### FR-10: Delete saved Texts

An entitled user can delete a saved Text they own from the Library.

**Consequences (testable):**
- The owning user can delete a saved Text.
- Deleted Texts are no longer available in the owning user's Library view.
- Ownership is enforced on the backend before deletion succeeds.
- Deleting a Text does not require deleting its entire Folder.

### 4.4 Flashcards and Review Scheduling
**Description:** Kotobuddy turns useful reading discoveries into a recurring retention workflow. Users can create Flashcards from Tokens and review Due Flashcards using a real Scheduler rather than hardcoded intervals. Realizes UJ-2.

**Functional Requirements:**

#### FR-11: Create Flashcards from Tokens

An entitled user can add a Token from the Reader to Flashcards for later review. Realizes UJ-2.

**Consequences (testable):**
- The Reader exposes an Add to Flashcards action from Token detail.
- Flashcard creation stores the lexical fields needed for review and provenance.
- The system prevents duplicate Flashcards for the same user and normalized lemma in v1.
- If a normalized lemma already exists in the user's Flashcard collection, the Reader shows that state clearly and disables or greys out the Add to Flashcards action.

#### FR-12: Review Due Flashcards

An entitled user can load Due Flashcards and rate each review using standard SRS responses. Realizes UJ-2.

**Consequences (testable):**
- The system returns Due Flashcards for the current user.
- The review flow supports `Again`, `Hard`, `Good`, and `Easy` responses.
- Each response updates the Flashcard schedule and writes a review log entry.

#### FR-13: Real scheduling algorithm

The Scheduler uses a real spaced-repetition algorithm appropriate for production use instead of fixed handcrafted review intervals. Realizes UJ-2.

**Consequences (testable):**
- The scheduler persists review state needed to calculate future due dates.
- The system records review history for each Flashcard.
- The implementation supports FSRS if feasible in v1 or a justified fallback algorithm if not. [ASSUMPTION: FSRS is the preferred v1 target with SM-2 as fallback.]

### 4.5 Language Engine and API Foundation
**Description:** Kotobuddy is built as a clean SaaS foundation rather than a direct prototype port. Japanese parsing and dictionary behavior live behind a dedicated Language Engine abstraction, while the backend exposes versioned API routes and enforces ownership, security, and cost-aware performance controls. Realizes UJ-1, UJ-2.

**Functional Requirements:**

#### FR-14: Versioned backend API

The system exposes product functionality through versioned API namespaces that separate auth, billing, reader, library, flashcard, and review concerns.

**Consequences (testable):**
- The backend serves routes under `/api/v1/...`.
- Route handlers are organized by domain boundary rather than prototype-era UI concerns.
- Protected routes require authentication and entitlement checks unless explicitly marked public.

#### FR-15: Language Engine abstraction

The backend accesses Japanese parsing and dictionary behavior through a dedicated Language Engine interface rather than coupling route handlers directly to specific parser libraries.

**Consequences (testable):**
- Reader analysis routes call a language-engine service boundary.
- The Japanese implementation remains swappable without rewriting route contracts.
- Future language support can be added by implementing new engine classes instead of scattering language-specific logic throughout the codebase.

#### FR-16: Cost-aware performance and abuse controls

The system protects analysis endpoints and lookup-heavy workflows with pragmatic performance and abuse controls suitable for a low-cost solo-founder SaaS.

**Consequences (testable):**
- The system deduplicates repeated lookup keys during analysis.
- The system applies rate limiting to auth, billing, and analysis endpoints.
- The system validates input size to reduce abuse and runaway processing cost.

## 5. Cross-Cutting NFRs
- **Security:** Passwords are hashed with a strong password hashing algorithm, sessions are stored server-side or as securely verifiable session records, session tokens are not stored in plaintext, and Stripe webhooks are signature-verified.
- **Authorization:** Every user-owned resource is scoped by `user_id`, and every protected read/write action is ownership-checked on the backend.
- **Performance:** Initial Reader analysis should feel fast enough to preserve reading flow for typical pasted passages, with caching and lookup deduplication prioritized over premature infrastructure spend.
- **Reliability:** Subscription state changes and review logs are written idempotently where required, especially around Stripe webhook processing.
- **Observability:** The system emits structured logs and actionable error traces for auth, billing, reader analysis, and review workflows without leaking secrets or stack traces to end users.
- **Accessibility:** The Reader and review flows must be keyboard-usable and visually clear enough for long study sessions on desktop-class browsers.

## 6. Constraints and Guardrails

### 6.1 Cost
- V1 should minimize recurring infrastructure costs and avoid unnecessary paid services.
- The product should prefer managed low-cost building blocks such as Vercel, Neon, and a single low-cost backend host instead of a complex multi-service architecture.
- Background workers, queues, object storage, and heavy observability vendors should be deferred unless profiling or operational pain proves they are necessary.

### 6.2 Privacy and Content Handling
- Kotobuddy may store user-submitted Texts when the user explicitly saves them to the Library.
- The product should not assume that copyrighted or sensitive pasted content creates zero operator responsibility; v1 needs Terms of Service, a Privacy Policy, and a basic content-removal process even if the user is the party submitting the text.
- Unsaved Reader input may be cached only for the active session experience and short-lived operational needs, but should not become durable Library-style stored content unless the user explicitly saves it.
- Because browser-tab closure is not a reliable backend signal, any temporary unsaved Reader cache should expire by session end or short TTL rather than depending on explicit tab-close detection.
- Users must be able to delete their saved Texts and associated user-owned study data from the product surface, subject to narrowly scoped retention needed for billing or abuse prevention.

### 6.3 Product Shape
- The core value proposition is a polished web workflow for self-supplied Japanese text, not a free dictionary utility.
- Marketing surfaces can be publicly visible, but the actual study workflow is gated behind signup and Trial start.
- V1 should optimize for desktop-first quality while remaining functional on mobile browsers where feasible.
- After authentication, the default home surface is the Dashboard rather than dropping every user directly into the Reader.
- The Dashboard should highlight v1-native actions first: open the Reader, resume review, browse the Library, and manage the account or billing state.
- Future tools such as language islands may be acknowledged in roadmap messaging, but they are not active dashboard product modules in v1 unless explicitly reprioritized.

## 7. Information Architecture

### 7.1 Public Surfaces
- Landing page
- Pricing page
- Login and registration page
- Marketing walkthrough or lightweight demo section

### 7.2 Authenticated Surfaces
- Dashboard
- Reader input and analysis surface
- Interactive Reader result surface
- Saved Text Library
- Folder view within the Library
- Review surface
- Flashcard deck or study list surface
- Account and billing settings
## 8. Non-Goals (Explicit)
- Kotobuddy v1 is not a direct web port of the prototype's terminal UI.
- Kotobuddy v1 is not a curated-content reader like Satori Reader.
- Kotobuddy v1 is not a general-purpose multi-language platform.
- Kotobuddy v1 is not an AI tutoring or grammar-explanation product.
- Kotobuddy v1 is not a social learning community or classroom tool.
- Kotobuddy v1 is not a kanji-first curriculum app, handwriting trainer, or Duolingo-style streak game.

## 9. MVP Scope

### 9.1 In Scope
- Public landing, pricing, authentication, and billing entry flows.
- Public product walkthrough or demo section on the marketing side.
- Backend-owned sessions with secure cookie auth.
- Google OAuth and email/password authentication.
- Forgot-password flow for email/password Accounts.
- Stripe checkout, trial, webhook sync, and customer portal.
- Subscription-gated access to all real product surfaces after signup and Trial start.
- Authenticated Dashboard as the default post-login home.
- Interactive Japanese Reader for pasted Japanese text.
- Token detail with learner-friendly lexical information.
- Saved Text Library.
- One-level Folder organization for saved Texts.
- Flashcard creation from Tokens.
- Lemma-based Flashcard deduplication with disabled add action for already-saved words.
- Due-card review workflow with a real Scheduler.
- Versioned API foundation and Postgres-backed persistence.

### 9.2 Out of Scope for MVP
- AI grammar explanations, chatbot help, or sentence breakdowns. Deferred to v2.
- Anki `.apkg` flashcard export. Nice-to-have, but deferred unless it becomes nearly free to implement after core v1 workflows are stable.
- Audio, shadowing, speech recognition, or transcript ingestion pipelines. Deferred to later phases.
- Native mobile apps. Web-first keeps build and operating cost lower for a solo founder.
- Multi-language support. The architecture may prepare for it, but v1 ships only Japanese.
- Social features, classrooms, or team billing. Not required for first paid adoption.
- MFA, 2FA, and proprietary email verification flows. Helpful later, but not required for first paid launch.
- Saved Text export. Not required for v1.

## 10. Monetization
- Pricing target: seven-day free Trial followed by a $4.99/month Subscription.
- Monetization model: recurring subscription only in v1; no ad-supported mode and no broad free study tier.
- Paid value anchor: users are paying for a smoother end-to-end workflow across reading, lookup, saved context, and review, not for raw dictionary access alone.
- Packaging principle: the paywall should protect the actual study workflow while the public site explains the value clearly enough to motivate Trial starts.
- Launch-marketing principle: a lightweight walkthrough, screenshots, or recorded demo is sufficient for v1; a richer interactive demo can come later if it materially improves acquisition.

## 11. Success Metrics
**Primary**
- **SM-1**: A new user with an Active Entitlement can go from signup to first successful Reader analysis in under 10 minutes. Validates FR-1, FR-3, FR-4, FR-5, FR-6.
- **SM-2**: At least 60% of entitled users who complete one Reader analysis also create at least one Flashcard or save at least one Text during their first week. Validates FR-6, FR-8, FR-11.

**Secondary**
- **SM-3**: At least 40% of trial users complete two or more Reader sessions during their seven-day Trial. Validates FR-4, FR-5, FR-6, FR-9.
- **SM-4**: At least 25% of trial users convert to paid or remain active through the end of the first billing period. Validates FR-3, FR-4 and the overall product value chain. [ASSUMPTION: initial conversion goals will be refined once acquisition channels and baseline traffic quality are known.]

**Counter-metrics (do not optimize)**
- **SM-C1**: Do not maximize text-analysis throughput at the expense of learner-friendly output quality. Counterbalances SM-1.
- **SM-C2**: Do not increase conversion by blocking too much pre-value onboarding before the user understands the Reader's core benefit. Counterbalances SM-4.

## 12. Competitive Positioning
- Kotobuddy should position itself against fragmented workflows rather than claiming no adjacent product exists.
- Satori Reader remains a strong benchmark for reading polish and study feel, but it is curated-content-first rather than paste-anything-first.
- LingQ and Manabi Reader demonstrate that importable reading workflows exist, which means Kotobuddy wins by delivering a cleaner dedicated Japanese web SaaS experience, sharper learner-first UX, and tighter Reader-to-Library-to-SRS integration.
- Yomitan remains a strong free alternative for lookup-plus-Anki users, so Kotobuddy must justify payment through saved workflow coherence and lower friction, not by competing as a browser extension.

## 13. Assumptions Index
- Inline assumption from §4.2 FR-5 — Fugashi with IPADic remains the initial v1 parser choice.
- Inline assumption from §4.4 FR-13 — FSRS is the preferred v1 target with SM-2 as fallback.
- Inline assumption from §6.2 — temporary unsaved Reader cache expires by session end or short TTL rather than being persisted as durable content.
- Inline assumption from §11 SM-4 — conversion goals will be refined after early traffic and acquisition quality are observable.
