---
stepsCompleted:
  - 1
  - 2
inputDocuments:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
  - /Users/dane/dev/kotobuddy/README.md
---

# kotobuddy - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for kotobuddy, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: A visitor can create an account and authenticate using email/password and Google OAuth to access Kotobuddy.

FR2: A local email/password account can recover access through a secure password reset flow without manual founder intervention.

FR3: Protected product functionality is accessible only to authenticated accounts with an active entitlement, enforced by the backend.

FR4: A user can start a seven-day trial, convert into a recurring monthly subscription, and manage billing through Stripe-hosted flows.

FR5: An entitled user can submit Japanese text for structured analysis through the Reader and receive tokenized output from the Japanese Language Engine.

FR6: An entitled user can study analyzed text through a natural inline reading UI with clickable tokens that preserve reading flow.

FR7: An entitled user can inspect a token and see learner-friendly lexical details including surface form, lemma, reading, part of speech, and definition.

FR8: An entitled user can save an analyzed text with a title into the Library, optionally assigning it to a Folder.

FR9: An entitled user can browse saved texts, view one-level folders, and reopen any saved text they own into the interactive reading experience.

FR10: An entitled user can delete a saved text they own without deleting its containing folder.

FR11: An entitled user can create flashcards from reader tokens, with duplicate prevention by normalized lemma and a clear already-saved state.

FR12: An entitled user can load due flashcards and answer with Again, Hard, Good, and Easy review responses.

FR13: The scheduler uses a real spaced-repetition algorithm and persists review state and history for future due-date calculation.

FR14: The backend exposes product functionality through versioned `/api/v1` routes separated by auth, billing, reader, library, flashcard, and review concerns.

FR15: Japanese parsing and dictionary behavior are accessed through a dedicated Language Engine interface instead of being coupled directly to route handlers.

FR16: The system applies pragmatic performance and abuse controls including lookup deduplication, input validation, and rate limiting for sensitive endpoints.

### NonFunctional Requirements

NFR1: Passwords must be hashed strongly, session tokens must not be stored in plaintext, and Stripe webhooks must be signature-verified.

NFR2: Every user-owned resource must be scoped by `user_id`, and protected read and write actions must be ownership-checked on the backend.

NFR3: Reader analysis must feel fast enough to preserve reading flow for typical pasted passages, prioritizing caching and lookup deduplication over expensive infrastructure.

NFR4: Subscription state changes and review logs must be written idempotently where required, especially around Stripe webhook processing.

NFR5: The system must emit structured logs and actionable error traces for auth, billing, reader analysis, and review workflows without leaking secrets or stack traces.

NFR6: Reader and review flows must be keyboard-usable and visually clear for long study sessions on desktop-class browsers.

NFR7: V1 must minimize recurring infrastructure cost and prefer low-cost managed building blocks instead of a complex multi-service architecture.

NFR8: Background workers, queues, object storage, and heavy observability vendors should be deferred unless profiling or operational needs justify them.

NFR9: Saved texts may persist only when explicitly saved; unsaved reader input must remain temporary and expire by session end or short TTL.

NFR10: V1 must include Terms of Service, a Privacy Policy, and a basic content-removal posture rather than assuming zero operator responsibility for pasted content.

NFR11: Users must be able to delete their saved texts and associated study data from product surfaces, subject to narrow billing or abuse-prevention retention needs.

NFR12: Marketing may be public, but real study workflows are gated behind signup and trial start, with Dashboard as the default authenticated home.

NFR13: V1 should optimize for desktop-first quality while remaining functional on mobile browsers where feasible.

### Additional Requirements

- Build on the existing split-project scaffold already committed in the repository rather than regenerating the repo from scratch. Stories should extend the current `frontend/` and `backend/` foundations and preserve the agreed directory boundaries.
- Use Next.js App Router with TypeScript on the frontend and FastAPI with Python on the backend.
- Use PostgreSQL as system of record, with SQLAlchemy 2.x and Alembic for database modeling and migrations.
- Use backend-owned session authentication with secure HttpOnly cookies and a unified account model that can support both local credentials and Google OAuth identities.
- Support password reset through signed, time-limited, single-use tokens for local accounts.
- Keep all product APIs under `/api/v1` with thin route handlers, domain-oriented services, and normalized error responses shaped as `code`, `message`, and optional `details`.
- Keep the Japanese Language Engine as an internal service boundary, with reader routes delegating analysis to it rather than embedding parser logic in transport code.
- Centralize token normalization so flashcard deduplication behavior cannot drift across endpoints.
- Use TanStack Query for authenticated frontend server state and keep ephemeral UI state local or feature-local.
- Use the architecture’s naming and consistency rules: backend internal `snake_case`, frontend API boundary `camelCase`, ISO 8601 UTC datetimes, and stable error categories.
- Preserve service boundaries across `auth`, `billing`, `reader`, `library`, `flashcards`, `reviews`, and `language_engine`; do not move business logic into Next.js presentation components or FastAPI route handlers.
- Treat Stripe, Neon, OAuth apps, deployment credentials, and email credentials as real owner-controlled integrations that must be provisioned and wired for production, not mocked indefinitely.
- Include request correlation IDs, structured logging, and security headers in the backend foundation.
- Plan for no dedicated queue or worker tier in v1 unless Stripe webhook or analysis pressure proves it necessary.
- Implementation should explicitly handle exact dependency pinning during bootstrap execution and choose a concrete email provider during auth/billing implementation.

### UX Design Requirements

UX-DR1: Implement a calm, bookish visual direction centered on paper-and-ink surfaces, restrained accents, and a reading-first tone rather than generic AI SaaS styling.

UX-DR2: Implement the typography contract using literary serif display treatment for headline moments, IBM Plex Sans style utility text, and readable Japanese serif typography for the reader surface.

UX-DR3: Use the defined color-token system for light and dark themes, reserving primary blue for trust/navigation, ember for study/save emphasis, and token highlight colors only for active reading interaction.

UX-DR4: Keep public marketing, authentication, and authenticated app shells visually and structurally separate, with marketing focused on walkthrough value rather than immediate product use.

UX-DR5: Build a public landing flow that explains the paste-anything Japanese promise and routes clearly to pricing, demo/walkthrough, login, and trial signup.

UX-DR6: Build the authenticated shell around Dashboard, Reader, Library, Flashcards, Review, and Settings navigation, with Dashboard acting as a route-back-to-study surface rather than a metrics console.

UX-DR7: Implement Dashboard action cards as calm work-area cards that route into Reader, due Review, Library, and Billing rather than analytics widgets.

UX-DR8: Implement the Reader input panel with paste field and generate action, keeping title entry for the save flow rather than before first analysis.

UX-DR9: Implement the Reader session as a natural prose-like reading surface with inline interactive tokens, not bulky button-per-token controls.

UX-DR10: Implement a token detail panel that shows surface form, lemma, reading, part of speech, learner-friendly definition, source context, and an Add to Flashcards action.

UX-DR11: Implement the duplicate-flashcard state so Add to Flashcards becomes disabled or greyed out with explicit “Already in your study list.” style messaging.

UX-DR12: Implement Save Text flows with title and optional Folder selection, including inline folder creation when needed without forcing users out of reading context.

UX-DR13: Implement Library browsing with saved text rows, one-level folder cards, useful empty states, and the ability to reopen saved analyses directly back into study context.

UX-DR14: Implement Review as a calm one-card-at-a-time recall flow with Again, Hard, Good, and Easy actions plus a completion state that routes users back toward Reader or Flashcards.

UX-DR15: Implement subscription-required and billing callouts with respectful, direct copy rather than manipulative urgency or guilt framing.

UX-DR16: Support the defined state patterns for cold open, no saved texts, no folders, no due cards, analysis loading, analysis failure, duplicate flashcard, trial active, inactive subscription, and degraded network states.

UX-DR17: Enforce interaction rules that keep hover additive rather than required, avoid stacked modal flows, avoid gesture-only behavior, and avoid giant animated token controls.

UX-DR18: Meet the accessibility floor: interactive tokens keyboard focusable in logical order, selected token state announced clearly, all critical actions text-labeled, and error/billing/duplicate states conveyed through text rather than color alone.

UX-DR19: Honor the responsive behavior contract: two-column reader on large screens, simplified tablet layout, and vertically stacked mobile layout with detail panel as a bottom sheet or full-width section.

UX-DR20: Preserve the product voice and tone as calm, literate, and competent, avoiding streak language, exaggerated AI framing, patronizing beginner-teacher language, or over-celebratory system copy.

### FR Coverage Map

### FR Coverage Map

FR1: Epic 1 - Enable account creation and sign-in for trial-based access.
FR2: Epic 1 - Recover local-account access securely through password reset.
FR3: Epic 1 - Enforce backend-gated access to authenticated product surfaces.
FR4: Epic 1 - Start and manage trial/subscription access through Stripe.
FR5: Epic 2 - Analyze pasted Japanese text through the Reader.
FR6: Epic 2 - Present analyzed text in a natural interactive reading surface.
FR7: Epic 2 - Show learner-friendly token detail during study sessions.
FR8: Epic 3 - Save analyzed texts into the user’s personal library.
FR9: Epic 3 - Browse folders and reopen saved reading sessions.
FR10: Epic 3 - Delete saved texts while preserving folder structure.
FR11: Epic 4 - Add reader vocabulary to flashcards with lemma-based deduplication.
FR12: Epic 4 - Review due flashcards with standard SRS responses.
FR13: Epic 4 - Persist and update review schedules through a real scheduler.
FR14: Epic 1 - Establish the versioned API and product boundary model that serves access and app entry.
FR15: Epic 2 - Route reading analysis through the Language Engine abstraction.
FR16: Epic 2 - Protect analysis-heavy workflows with validation, deduplication, and abuse controls.

## Epic List

### Epic 1: Paid Access, Trial Onboarding, and Gated App Entry
Users can understand the product, create an account, start a trial, sign in, recover access, and reach the authenticated dashboard only when entitled.
**FRs covered:** FR1, FR2, FR3, FR4, FR14.

### Epic 2: Interactive Reader for Self-Supplied Japanese Text
Entitled users can paste Japanese text, generate a study-ready reading session, inspect tokens inline, and receive fast, learner-friendly analysis through the Reader.
**FRs covered:** FR5, FR6, FR7, FR15, FR16.

### Epic 3: Personal Library and Folder-Based Reading Continuity
Users can preserve analyzed texts, organize them into folders, reopen them later, and manage their reading archive as an ongoing study library.
**FRs covered:** FR8, FR9, FR10.

### Epic 4: Flashcards and Review Loop from Real Reading
Users can turn encountered vocabulary into deduplicated flashcards and complete scheduled reviews that reinforce what they discovered while reading.
**FRs covered:** FR11, FR12, FR13.

## Epic 1: Paid Access, Trial Onboarding, and Gated App Entry

Users can understand the product, create an account, start a trial, sign in, recover access, and reach the authenticated dashboard only when entitled.

### Story 1.1: Public marketing and trial-entry surfaces

As a prospective subscriber,
I want a polished public landing, pricing, and walkthrough flow,
So that I can understand Kotobuddy’s value and start a trial confidently.

**Acceptance Criteria:**

**Given** I visit the public site while unauthenticated
**When** I open the landing page, pricing page, or walkthrough page
**Then** I see the calm reading-first visual direction, core value proposition, and clear routes to register, log in, and view pricing
**And** the actual study workflow is not usable without signup and trial start.

**Given** the current scaffold already contains marketing route groups and shared styling
**When** this story is implemented
**Then** those scaffolded surfaces are extended rather than regenerated
**And** the implementation preserves the existing Next.js route structure and design-token direction from the UX documents.

### Story 1.2: Local account registration and secure session login

As a new or returning user,
I want to register and log in with email and password,
So that I can access the product through a secure server-managed session.

**Acceptance Criteria:**

**Given** I submit valid registration details from the register flow
**When** the backend creates my account
**Then** my password is stored as a secure hash
**And** my account record is persisted with the fields needed for future session and billing flows.

**Given** I submit valid local login credentials
**When** authentication succeeds
**Then** the backend creates a server-managed session record
**And** the response sets a secure HttpOnly session cookie instead of exposing a client-managed token.

**Given** I submit invalid registration or login input
**When** the request fails validation or authentication
**Then** the API returns the normalized error shape defined by the architecture
**And** the frontend preserves user-friendly form feedback without leaking internals.

### Story 1.3: Password reset for local accounts

As a local-account user,
I want to recover my password without founder intervention,
So that I can regain access if I forget my credentials.

**Acceptance Criteria:**

**Given** I use the forgot-password flow with a valid local account email
**When** the backend accepts the request
**Then** it creates a signed, time-limited, single-use reset token
**And** the system is prepared to hand that token to the configured email-delivery integration.

**Given** I open a valid reset link and submit a new password
**When** the reset succeeds
**Then** the password hash is replaced
**And** the reset token is invalidated so it cannot be reused.

**Given** the account is Google-only or the token is invalid or expired
**When** I try to use password recovery
**Then** the flow rejects the reset safely
**And** the response does not reveal sensitive account-state details.

### Story 1.4: Google OAuth sign-in with unified account sessions

As a user who prefers Google login,
I want to authenticate with Google,
So that I can access Kotobuddy without creating a separate password flow.

**Acceptance Criteria:**

**Given** I choose Google sign-in from the auth surface
**When** the OAuth flow succeeds
**Then** the backend links or creates a unified account record
**And** it issues the same backend-owned session model used by local login.

**Given** OAuth credentials or callback handling are misconfigured
**When** sign-in cannot complete
**Then** the user receives a clear retry-safe error state
**And** the implementation keeps provider-specific logic inside the integration boundary.

### Story 1.5: Trial activation, entitlement checks, and gated dashboard entry

As a newly authenticated user,
I want my product access to reflect trial and entitlement status,
So that only active subscribers or trial users can use the study surfaces.

**Acceptance Criteria:**

**Given** I complete the initial trial-start path
**When** my entitlement becomes active
**Then** I can reach the authenticated Dashboard and protected app routes
**And** backend entitlement checks allow access for trialing or active subscription states only.

**Given** I am unauthenticated or do not have an active entitlement
**When** I request protected routes or APIs
**Then** the backend denies access
**And** the frontend routes me to login or the subscription-required recovery path instead of exposing study functionality.

**Given** the backend serves app functionality
**When** this story is completed
**Then** protected access flows are mounted under `/api/v1`
**And** auth and entitlement concerns remain separated by the architecture’s domain boundaries.

### Story 1.6: Stripe subscription lifecycle and billing management

As a trial user approaching paid usage,
I want to start, convert, and manage my subscription through Stripe,
So that I can continue using Kotobuddy without manual billing support.

**Acceptance Criteria:**

**Given** I need to start or continue paid access
**When** I trigger the billing flow
**Then** the backend creates a Stripe Checkout session for the configured product and price
**And** the frontend routes me through the hosted checkout experience.

**Given** Stripe sends subscription lifecycle webhooks
**When** the backend receives them
**Then** webhook signatures are verified
**And** local subscription state is updated idempotently for trialing, active, canceled, or expired access states.

**Given** I am an authenticated account holder
**When** I open billing settings
**Then** I can launch a Stripe customer portal session
**And** the UI shows respectful billing-state messaging consistent with the UX spec.

### Story 1.7: Account settings, self-service access management, and automatic trial provisioning

As an authenticated account holder,
I want my account to come online with trial access and a real settings surface,
So that I can immediately use Kotobuddy and manage password or billing details without founder intervention.

**Acceptance Criteria:**

**Given** I create a new local account or complete first-time Google sign-in
**When** account creation succeeds
**Then** the backend automatically provisions the seven-day trial subscription record
**And** the new account becomes entitled without requiring a second manual trial-start action.

**Given** I open account settings while authenticated
**When** the page loads successfully
**Then** I see my profile identity, authentication method, and current access state
**And** I can reach the correct self-service actions for password recovery and billing management from that surface instead of a placeholder page.

**Given** my account uses Google-only authentication
**When** I open account settings
**Then** the UI explains that password login is not enabled for that account
**And** it avoids showing dead-end password controls while still exposing billing and account-context actions.

**Given** billing or account data is temporarily unavailable
**When** the settings surface cannot load one part of the page
**Then** it shows clear recovery messaging and retry-safe actions
**And** it never collapses into an empty shell or misleading blank state.

## Epic 2: Interactive Reader for Self-Supplied Japanese Text

Entitled users can paste Japanese text, generate a study-ready reading session, inspect tokens inline, and receive fast, learner-friendly analysis through the Reader.

### Story 2.1: Generate an analyzed reader session from pasted Japanese text

As an entitled learner,
I want to paste Japanese text and generate an analyzed reader session,
So that I can begin studying real material I care about.

**Acceptance Criteria:**

**Given** I am authenticated and entitled
**When** I submit Japanese text within the allowed input limit from the Reader
**Then** the backend accepts the request through `/api/v1/reader`
**And** returns a structured analysis response with a session identifier and token list.

**Given** the current scaffold already contains reader routes, schemas, and a language-engine boundary
**When** this story is implemented
**Then** the existing scaffold is extended with real reader request and response behavior
**And** business logic remains outside presentation components and route handlers.

**Given** analysis is in progress or fails
**When** I stay on the Reader surface
**Then** the UI exposes loading and error states clearly
**And** my pasted text remains intact for retry.

### Story 2.2: Language Engine tokenization and learner-friendly lexical output

As a reader studying unfamiliar text,
I want token analysis to return useful lexical information,
So that I can understand what each selected word means without raw dictionary overload.

**Acceptance Criteria:**

**Given** the Reader submits Japanese text for analysis
**When** the Language Engine processes it
**Then** the engine returns tokens with surface form, lemma, reading, part of speech, and learner-friendly definitions
**And** reader routes consume that output through the language-engine interface rather than directly invoking parser libraries.

**Given** the product’s original prototype validated the parsing direction
**When** the initial implementation is wired
**Then** it preserves or improves the learner-friendly characteristics of the prototype flow
**And** keeps parser- and dictionary-specific code isolated inside the Japanese engine implementation.

### Story 2.3: Natural interactive reading surface with token selection

As an entitled learner,
I want analyzed text rendered as natural prose with subtle interactivity,
So that reading still feels like reading instead of clicking through buttons.

**Acceptance Criteria:**

**Given** a completed reader session
**When** the analysis result is rendered
**Then** the text appears in a natural reading layout instead of a button-per-token control grid
**And** each interactive token is focusable and selectable without breaking reading flow.

**Given** I hover, focus, click, or tap a token
**When** that token becomes selected
**Then** the UI applies the defined token highlight treatment
**And** the state transition works on desktop and mobile-capable layouts.

### Story 2.4: Token detail panel and transient session continuity

As a learner reading an analyzed passage,
I want token detail to open beside my text and persist through the active session,
So that I can inspect vocabulary without losing study context.

**Acceptance Criteria:**

**Given** I select a token in a reader session
**When** the detail panel opens
**Then** it shows lemma, surface form, reading, part of speech, learner-friendly definition, and the flashcard action area
**And** the information is presented in a calm side-panel or stacked-mobile layout consistent with the UX spec.

**Given** the text has not been explicitly saved to the Library
**When** I continue interacting during the active session
**Then** the backend may keep transient reader-session state for short-lived continuity
**And** that unsaved state is not treated as durable library content.

### Story 2.5: Reader performance safeguards and abuse controls

As the product owner operating a low-cost SaaS,
I want the reader workflow protected against wasteful or abusive analysis patterns,
So that the product stays responsive and affordable.

**Acceptance Criteria:**

**Given** a reader analysis request contains repeated lookup targets
**When** the backend enriches token data
**Then** repeated lookup keys are deduplicated
**And** the design supports reuse of lookup results within the same analysis session.

**Given** sensitive endpoints such as auth, billing, or analysis are exposed publicly to authenticated traffic
**When** this story is implemented
**Then** rate limiting and input-size validation are applied at the backend boundary
**And** logging includes enough request context to support operational diagnosis without exposing secrets.

## Epic 3: Personal Library and Folder-Based Reading Continuity

Users can preserve analyzed texts, organize them into folders, reopen them later, and manage their reading archive as an ongoing study library.

### Story 3.1: Save analyzed texts into the user’s library

As a reader studying meaningful content,
I want to save an analyzed text with a title,
So that useful reading sessions become durable study assets.

**Acceptance Criteria:**

**Given** I have a successfully analyzed reader session
**When** I choose to save it with a title
**Then** the backend creates a saved-text record associated with my user ID
**And** it persists the text and analysis data required to reopen it without forced re-analysis.

**Given** I attempt to save text before analysis succeeds
**When** I trigger the save action
**Then** the system blocks the save gracefully
**And** explains that only analyzed text can be saved.

### Story 3.2: Create folders and organize saved texts by source

As a learner reading a book or repeated source,
I want to group saved texts into folders,
So that my library feels like a coherent study archive rather than loose snippets.

**Acceptance Criteria:**

**Given** I am saving or managing a saved text
**When** I assign it to an existing folder or create a new folder inline
**Then** the system stores the one-level folder relationship for my account
**And** the flow does not force me to leave the reading context.

**Given** I open the Library
**When** folders and saved texts are available
**Then** I can browse folder cards and see the grouped source structure
**And** the UI supports useful empty states when folders do not yet exist.

### Story 3.3: Browse and reopen saved analyses

As a returning user,
I want to browse previously saved texts and reopen them,
So that I can continue a book or revisit prior study context quickly.

**Acceptance Criteria:**

**Given** I own one or more saved texts
**When** I open the Library or a Folder detail view
**Then** I see saved-text metadata such as title and timestamps
**And** I can reopen a saved analysis into the interactive reading experience.

**Given** I try to access a saved text that does not belong to me
**When** I request it directly by ID
**Then** the backend denies access through ownership enforcement
**And** no foreign saved-text data is exposed.

### Story 3.4: Delete saved texts without breaking folder continuity

As a user curating my library,
I want to delete saved texts I no longer need,
So that my archive stays useful without forcing me to delete entire folders.

**Acceptance Criteria:**

**Given** I own a saved text
**When** I delete it from the Library or saved-text detail flow
**Then** the saved text is removed from my library views
**And** the containing folder remains intact unless explicitly emptied by user action later.

**Given** I try to delete a saved text I do not own
**When** the backend evaluates the request
**Then** it rejects the action through server-side ownership checks
**And** the UI surfaces a safe failure state.

## Epic 4: Flashcards and Review Loop from Real Reading

Users can turn encountered vocabulary into deduplicated flashcards and complete scheduled reviews that reinforce what they discovered while reading.

### Story 4.1: Create lemma-normalized flashcards from reader tokens

As a learner discovering useful vocabulary while reading,
I want to add a token to my study list as a flashcard,
So that I can review important words later without building a deck from scratch.

**Acceptance Criteria:**

**Given** I select a token from an analyzed reader session
**When** I choose Add to Flashcards
**Then** the backend creates a flashcard record tied to my account and the token’s normalized lemma
**And** it stores the lexical fields and provenance needed for future review.

**Given** I already have a flashcard for the same normalized lemma
**When** I inspect that token in the Reader
**Then** the Add to Flashcards action is disabled or greyed out
**And** the UI clearly communicates that the word is already in my study list.

### Story 4.2: Browse the flashcard study list

As a learner managing accumulated vocabulary,
I want a flashcard list surface,
So that I can see what I have already chosen to study from my reading.

**Acceptance Criteria:**

**Given** I have saved flashcards
**When** I open the Flashcards surface
**Then** I can view my existing study items with the core lexical information needed to recognize them
**And** the surface is scoped to my account only.

**Given** I have no flashcards yet
**When** I open the Flashcards surface
**Then** I see an empty state that routes me back toward Reader-based vocabulary collection.

### Story 4.3: Due-card queue and real scheduling persistence

As a learner coming back to review,
I want the product to decide which cards are due and update future timing realistically,
So that the review loop reflects an actual spaced-repetition system.

**Acceptance Criteria:**

**Given** I have flashcards with stored review state
**When** I request my due queue
**Then** the backend returns cards due for the current user only
**And** the scheduler uses a real spaced-repetition algorithm target with persisted review state and history.

**Given** I answer a review card with Again, Hard, Good, or Easy
**When** the backend processes that response
**Then** it updates the flashcard’s review state and due date
**And** it writes a review log entry for the action.

### Story 4.4: Calm review-session experience and completion states

As a learner in a study session,
I want a focused one-card-at-a-time review flow,
So that I can complete due reviews without distraction.

**Acceptance Criteria:**

**Given** I open the Review surface and have due cards
**When** I progress through a review session
**Then** I am shown one card at a time with Again, Hard, Good, and Easy actions
**And** the interaction is usable by keyboard as well as pointer.

**Given** I complete all due cards or have none due
**When** the queue is exhausted
**Then** the UI shows a calm completion or empty state
**And** it routes me back toward Reader or Flashcards instead of dead-ending.
