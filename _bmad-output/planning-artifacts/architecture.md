---
stepsCompleted:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
inputDocuments:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
  - /Users/dane/dev/kotobuddy/_bmad-output/project-context.md
  - https://github.com/aegio22/kotobuddy
workflowType: 'architecture'
lastStep: 8
status: 'complete'
project_name: 'kotobuddy'
user_name: 'dane'
date: '2026-06-05'
completedAt: '2026-06-05'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
Kotobuddy currently defines 16 functional requirements across five architectural capability areas: access and monetization, reader analysis and interaction, saved-text library behavior, flashcard review workflows, and platform foundations. Architecturally, this means the system must support both conventional SaaS account flows and a specialized language-processing workflow. The reader path is the product center: authenticated and entitled users submit Japanese text, receive analyzed token output, inspect enriched token details, optionally save texts into the Library, and create Flashcards from normalized vocabulary items. Supporting features such as Folders, Dashboard navigation, and review scheduling expand the product beyond a single analysis endpoint into a cohesive application surface with multiple durable user-owned domains.

The product also requires clear domain boundaries. Authentication, billing, reader analysis, library management, flashcards, and reviews are already separated at the PRD level and should likely remain separated at the service and API boundary level. The PRD further establishes that the Japanese Language Engine is a dedicated architectural concern rather than an implementation detail inside controller code.

**Non-Functional Requirements:**
Several NFRs will materially shape the architecture. Security requirements include backend-owned sessions, secure cookie handling, password hashing, Stripe webhook verification, and strict ownership enforcement for every user-owned resource. Reliability requirements include idempotent subscription-state changes and persisted review history. Performance requirements are especially important in the reader workflow: analysis must feel fast enough to preserve reading flow, and the system must deduplicate repeated lookup keys and avoid wasteful dictionary work. Observability is required, but under cost constraints, suggesting pragmatic logging and error monitoring rather than a heavy platform investment. Accessibility also matters because the product centers on long reading and review sessions in desktop-class browsers.

The privacy and content-handling rules are also architecturally important. Saved Texts may persist durably when users choose to save them, but unsaved reader input should remain temporary and expire by session end or short TTL. The system also cannot rely on browser-tab closure as a backend cleanup signal. This creates a distinction between temporary analysis state and durable Library state that should be reflected in the system design.

**Scale & Complexity:**
This is a medium-high complexity solo-founder SaaS. It is not large-scale enterprise software, but it has several interacting domains that raise architectural stakes: authentication, billing, subscription gating, domain-specific text analysis, normalized flashcard creation, library persistence, and review scheduling.

- Primary domain: full-stack web SaaS for language learning
- Complexity level: medium-high
- Estimated architectural components: 8-12 major components or service boundaries across frontend surfaces, backend domains, persistence, and external integrations

### Technical Constraints & Dependencies

The PRD already establishes meaningful technical constraints. The product is web-first and cost-sensitive, favoring a low-cost deployment profile over a complex distributed system. The architecture should support a Next.js frontend, Python/FastAPI backend, Postgres persistence, Stripe billing, and a dedicated Japanese parsing layer. The language analysis flow likely depends on Fugashi, IPADic, and dictionary lookup tools such as Jamdict or JMdict-derived data, but these should remain implementation details behind a stable language-engine boundary.

The architecture must also respect several product-shape constraints: the app is gated behind signup and Trial start, the Dashboard is the default authenticated home, the Library supports one-level Folders, and Flashcards deduplicate by normalized lemma rather than every surface form. The old prototype repository provides useful background on learner-oriented parsing choices, but its terminal UI, local-app assumptions, and simple SRS behavior should not be inherited as architecture.

### Cross-Cutting Concerns Identified

Authentication and entitlement enforcement affect nearly every protected route and frontend surface. Billing correctness and webhook idempotency affect subscription truth and therefore access control. Japanese parsing and dictionary enrichment affect performance, caching, and API response design. Resource ownership affects Library, Folders, Flashcards, and review logs. Flashcard normalization affects both analysis output and study-state consistency. Temporary versus durable text handling affects persistence design and privacy posture. Finally, low-cost operation affects infrastructure choices, observability scope, and whether background processing is introduced at all.

## Starter Template Evaluation

### Primary Technology Domain

Full-stack web SaaS with a split architecture: Next.js frontend plus FastAPI backend, based on project requirements analysis and explicit technical preferences already present in the PRD.

### Starter Options Considered

**Option 1: Official Next.js starter + lightweight FastAPI backend scaffold**
This option uses the official `create-next-app` CLI for the frontend and a lightweight `uv`-managed FastAPI project scaffold for the backend.

**Why it fits:**
- Aligns directly with the preferred stack already captured in the PRD
- Preserves freedom to implement backend-owned sessions instead of inheriting a token-auth template
- Keeps the Japanese Language Engine isolated in the Python backend where it belongs
- Minimizes overbuilt infrastructure and reduces solo-founder maintenance burden
- Fits a low-cost split deployment model well

**Trade-offs:**
- Requires more initial assembly than a one-click full-stack boilerplate
- Shared conventions between frontend and backend must be defined explicitly by this architecture process

**Option 2: FastAPI Full Stack Template**
This official template provides a substantial amount of setup out of the box, including FastAPI, PostgreSQL, security defaults, password recovery, tests, Docker Compose, and a modern TypeScript frontend.

**Why it is attractive:**
- Strong batteries-included setup
- Good defaults for backend security and developer workflow
- Includes email-based password recovery and deployment guidance

**Why it is not the best fit here:**
- Frontend is React/Vite-based rather than Next.js-based
- Auth approach is more template-opinionated than the PRD's desired backend-owned session approach
- Docker-first operational shape is heavier than necessary for the cost-sensitive v1 target
- Would require significant adaptation, making it less of a shortcut than it first appears

### Selected Starter: Official Split-Starter Baseline

**Rationale for Selection:**
The selected foundation is a combined starter approach: official `create-next-app` for the frontend and a lightweight `uv` + FastAPI scaffold for the backend. This best matches the product's explicit stack preferences, keeps the Python language-processing domain in the right runtime, avoids inheriting conflicting auth assumptions, and stays lean enough for a solo-founder SaaS. It also creates clearer architectural boundaries for future AI agents implementing the system.

**Initialization Commands:**

```bash
npx create-next-app@latest frontend --ts --tailwind --eslint --app --src-dir --use-npm

uv init --package backend
cd backend
uv add "fastapi[standard]" pydantic-settings sqlalchemy alembic asyncpg
```

**Architectural Decisions Provided by Starter:**

**Language & Runtime:**
- Frontend uses TypeScript with the current official Next.js application starter
- Frontend runs on the current React ecosystem supported by Next.js
- Backend uses a modern Python project managed with `uv`
- Backend is ready for FastAPI development using `fastapi dev`

**Styling Solution:**
- Frontend starts with Tailwind CSS enabled through the official Next.js CLI
- This gives a fast path to building a polished SaaS interface without choosing a custom styling stack first

**Build Tooling:**
- Frontend gets official Next.js build tooling and development workflow
- Backend gets `pyproject.toml`-based dependency management and locking through `uv`
- This creates clean, modern build surfaces without requiring Docker-first local development

**Testing Framework:**
- The selected starter path does not over-prescribe testing from day one
- Testing decisions can be added intentionally in later architectural steps rather than inherited accidentally from a larger template

**Code Organization:**
- Frontend starts with App Router conventions and `src/` directory structure
- Backend starts as a packaged Python application, which is a better fit than a single-file script for growing into domain modules such as auth, billing, reader, library, flashcards, and the Japanese Language Engine
- This supports a clean split between transport, domain services, persistence, and language-processing modules

**Development Experience:**
- Frontend gets official hot-reload and current Next.js CLI defaults
- Backend gets lightweight Python environment management, dependency locking, and direct FastAPI dev-server support through `uv run fastapi dev`
- This setup is easy to understand, maintain, and evolve for a solo builder

**Note:** Project initialization using these commands should be the first implementation story.

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
- Use PostgreSQL as the system of record, with SQLAlchemy 2.x as the ORM layer and Alembic for migrations.
- Use Python and FastAPI for the backend application layer, keeping the validated Japanese tokenization and dictionary-enrichment path in the same runtime as the original proven prototype concepts.
- Use backend-owned session authentication with secure HttpOnly cookies and a unified account model supporting both email/password and Google OAuth.
- Use versioned REST APIs under `/api/v1` with thin route handlers and domain-oriented service layers.
- Keep the Japanese Language Engine as an internal backend application service, isolated from transport and persistence concerns.
- Use a split deployment model: Next.js frontend, FastAPI backend, Neon Postgres, and Stripe billing.
- Treat external service provisioning and account ownership as first-class production concerns, not post-build wiring tasks.

**Important Decisions (Shape Architecture):**
- Use Pydantic models for API contracts and validation boundaries.
- Use a targeted cache strategy only for dictionary lookup acceleration and similar derived read-heavy workloads.
- Use TanStack Query for authenticated frontend data fetching and mutation handling.
- Prefer local UI state over a heavyweight global state store until complexity proves otherwise.
- Use structured logging, request correlation, and basic operational monitoring from the start.

**Deferred Decisions (Post-MVP):**
- Heavy asynchronous job infrastructure unless real operational pressure emerges.
- Global distributed caching beyond narrow domain-specific optimization needs.
- Advanced analytics and observability platforms beyond pragmatic startup logging and error monitoring.
- Export features such as Anki package generation unless reprioritized after core workflows stabilize.

### Data Architecture

- **Primary database:** PostgreSQL, provisioned via Neon.
- **ORM approach:** SQLAlchemy 2.x for explicit control over data modeling and service boundaries.
- **Migration strategy:** Alembic for schema migrations; no schema creation at app startup.
- **Validation strategy:** Pydantic at API and settings boundaries.
- **Caching strategy:** narrow read-through or memoized caching for dictionary lookup and repeated lexical enrichment, not for canonical user-owned records.
- **Domain data model direction:** separate durable user domains for accounts, sessions, subscriptions, saved texts, folders, text tokens, flashcards, review logs, and dictionary cache records.

**Rationale:**
This approach preserves relational clarity for ownership-heavy SaaS data, supports migrations safely, and avoids hiding complexity behind overly magical abstractions.

### Authentication & Security

- **Authentication model:** backend-owned sessions stored as server-trusted session records, delivered via secure HttpOnly cookies.
- **Account model:** one user account can connect local credentials and Google OAuth identities.
- **Password recovery:** signed, time-limited, single-use password reset tokens for local accounts.
- **Authorization pattern:** backend ownership enforcement for every user-owned resource through domain-aware access checks.
- **Security middleware:** CORS, secure cookie settings, CSRF-aware session design, rate limiting for auth/billing/analysis endpoints, and webhook signature verification.
- **Secret handling:** all production credentials must be managed through environment-backed secret storage; no secrets in code or committed config.
- **Operational ownership requirement:** Neon, Stripe, OAuth apps, email provider credentials, and deployment credentials must be provisioned under founder-controlled real service accounts so the deployed product is actually connected to live infrastructure and recoverable by the product owner.

**Rationale:**
This matches the PRD's requirement for backend-enforced access control and reduces the risk of drifting into a token-centric frontend-auth design that conflicts with the intended SaaS model.

### API & Communication Patterns

- **API style:** REST under `/api/v1`.
- **Route design:** thin controllers or route handlers that delegate to domain services.
- **Service boundaries:** auth, billing, reader, library, flashcards, reviews, and language engine remain distinct backend modules.
- **Documentation approach:** OpenAPI generated from FastAPI, with architectural conventions documented separately.
- **Error handling:** consistent typed error responses, clear auth and billing failure states, and normalized validation errors.
- **Rate limiting:** applied especially to auth, billing, and analysis endpoints.
- **Inter-service communication:** in-process module boundaries for v1 rather than distributed services.

**Rationale:**
The system is complex enough to need strong boundaries, but not so large that separate deployable microservices are justified in v1.

### Frontend Architecture

- **Framework baseline:** Next.js App Router with TypeScript.
- **Rendering approach:** public marketing surfaces can use server-oriented rendering patterns; authenticated interactive study flows use client components where needed.
- **Data fetching:** TanStack Query for authenticated app data, mutation flows, retries, and cache invalidation.
- **State strategy:** local component state for token selection, detail panels, and review flow interaction; avoid introducing a global state library unless future complexity demands it.
- **Component architecture:** feature-oriented UI modules around dashboard, reader, library, folders, flashcards, review, and account/billing.
- **Performance approach:** optimize reader rendering and interaction responsiveness first; defer more exotic bundle strategies unless profiling shows a need.

**Rationale:**
This supports a highly interactive product surface without overcomplicating state management early.

### Infrastructure & Deployment

- **Frontend hosting:** Vercel.
- **Backend hosting:** one low-cost Python-capable host such as Render, Fly.io, or Railway.
- **Database hosting:** Neon Postgres.
- **Billing provider:** Stripe.
- **Environment strategy:** separate local, preview or staging if feasible, and production configuration through environment variables and provider-managed secrets.
- **CI/CD approach:** lightweight repository-based deployment pipeline with migration-aware backend deploys and environment-specific configuration.
- **Background processing stance:** no dedicated queue or worker tier in v1 unless Stripe, webhook, or text-analysis workloads demonstrate the need.
- **Monitoring and logging:** structured logs, request IDs, operational error visibility, and audit-relevant event logging around auth, billing, and review actions.
- **Operational integration requirement:** architecture must explicitly accommodate real service setup work, including Stripe product and price creation, webhook endpoint registration, OAuth callback configuration, Neon database provisioning, environment secret installation, and future credential rotation.

**Rationale:**
This preserves low operating cost while ensuring the application is designed for actual service integration, not just abstract compatibility.

### Decision Impact Analysis

**Implementation Sequence:**
1. Initialize frontend and backend foundations from the selected split starters.
2. Establish backend configuration, database connectivity, migrations, and core domain layout.
3. Implement session and auth foundation and account model.
4. Implement billing integration and entitlement checks.
5. Implement Japanese Language Engine service boundary and reader analysis flow.
6. Implement library and folder persistence.
7. Implement flashcards and review scheduling.
8. Add observability, security hardening, and deployment wiring to real provider accounts.

**Cross-Component Dependencies:**
- Auth and session decisions affect all protected frontend and backend flows.
- Billing and entitlement decisions affect route guards, dashboard behavior, and product access.
- Language engine design affects reader APIs, token persistence, flashcard normalization, and caching.
- Data model decisions affect library folders, review logs, and ownership enforcement.
- Real provider-account integration affects deployment readiness, callback design, webhook processing, and production recovery.

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined

**Critical Conflict Points Identified:**
7 major areas where AI agents could make different choices and create integration conflicts: naming, structure, API formats, validation boundaries, auth and billing enforcement, state handling, and operational logging.

### Naming Patterns

**Database Naming Conventions:**
- Table names use plural `snake_case`: `users`, `saved_texts`, `review_logs`
- Columns use `snake_case`: `user_id`, `created_at`, `stripe_customer_id`
- Foreign keys use explicit target naming: `user_id`, `saved_text_id`, `flashcard_id`
- Index names use `idx_<table>_<columnlist>`: `idx_flashcards_user_id_due_at`
- Unique constraints use `uq_<table>_<columnlist>`

**API Naming Conventions:**
- REST endpoints use plural resource naming where appropriate: `/texts`, `/cards`, `/reviews`
- Route parameters use `{resource_id}` style in documentation and framework-native path params in code
- JSON request and response fields use `camelCase` at the frontend boundary
- Backend internal models may remain `snake_case`, with explicit serialization aliases where needed
- Header names follow normal HTTP conventions; custom headers are minimized

**Code Naming Conventions:**
- React components use `PascalCase`: `ReaderTokenPanel`
- React component files use `PascalCase.tsx` for exported components
- Utility and hook files use `kebab-case` or domain-specific lowercase consistently:
  - `use-reader-analysis.ts`
  - `billing-client.ts`
- Python modules use `snake_case`
- Python classes use `PascalCase`
- Python functions and variables use `snake_case`

### Structure Patterns

**Project Organization:**
- Frontend is organized by feature/domain, not by generic type-only buckets
- Backend is organized by domain modules:
  - `auth`
  - `billing`
  - `reader`
  - `library`
  - `flashcards`
  - `reviews`
  - `language_engine`
- Route handlers stay thin and delegate to services
- Persistence access is separated from transport logic
- Shared utility code only goes into shared modules when used by multiple domains

**File Structure Patterns:**
- Tests are colocated or near the domain they validate, but follow one convention per app:
  - frontend: `*.test.ts(x)` near components/hooks
  - backend: domain-oriented test modules under `tests/`
- Configuration lives in explicit config modules, not scattered environment reads
- Static assets stay inside the frontend app boundary
- Architecture and planning docs remain under `_bmad-output/planning-artifacts`

### Format Patterns

**API Response Formats:**
- Success responses return direct resource-focused payloads, not unnecessary envelope wrappers, unless pagination or metadata is needed
- Paginated/list responses may use a structured envelope such as:
  - `items`
  - `nextCursor` or pagination metadata
- Error responses use a normalized shape:
  - `code`
  - `message`
  - optional `details`
- Validation errors are normalized rather than leaking raw framework internals to the frontend

**Data Exchange Formats:**
- JSON fields crossing the frontend boundary use `camelCase`
- Datetimes use ISO 8601 strings in UTC
- Booleans remain `true` and `false`
- Null is used deliberately; absent and null should not be mixed casually
- IDs are opaque strings at the API boundary even if backed by numeric or UUID storage internally

### Communication Patterns

**Event and Audit Patterns:**
- Internal event or audit names use dotted lowercase domain naming:
  - `billing.subscription_activated`
  - `reader.text_saved`
  - `reviews.card_answered`
- Webhook processing records both provider event identity and local processing outcome
- Request correlation IDs should flow through backend logs for auth, billing, reader analysis, and review actions

**State Management Patterns:**
- Server state lives in TanStack Query
- Ephemeral UI state lives locally in components or feature-local hooks
- No global client state library is introduced unless a later architecture revision approves it
- Mutations must explicitly invalidate or refresh affected queries rather than relying on ad hoc UI patching

### Process Patterns

**Error Handling Patterns:**
- Backend domain errors are translated into stable API error codes
- Auth failures, entitlement failures, ownership failures, validation failures, and system failures are distinct categories
- Frontend displays user-friendly messages while preserving structured machine-readable codes for logic paths
- Logging is richer than user messaging; sensitive internals never leak to the UI

**Loading and Retry Patterns:**
- Reader analysis, billing actions, and review submissions must expose explicit loading states
- Retries are automatic only for safe and idempotent fetches, not blindly for sensitive mutations
- Stripe webhook processing must be idempotent by design
- Temporary unsaved reader state may be cached by session or short TTL, but not treated like durable Library data

**Validation Patterns:**
- Backend is the source of truth for all business validation
- Frontend may provide UX-friendly pre-validation, but never replaces backend validation
- Entitlement and ownership checks always happen server-side
- Language-engine normalization rules must be centralized so flashcard deduplication does not vary by endpoint

### Agent Implementation Guardrails

- Do not place business logic in Next.js presentation components
- Do not place business logic directly in FastAPI route handlers
- Do not bypass service boundaries to write directly to persistence from unrelated modules
- Do not invent alternate response or error shapes per endpoint
- Do not create parallel token-normalization logic outside the Japanese Language Engine boundary
- Do not treat provider integration as mock-only plumbing; all integration code should anticipate real account configuration and secret-managed deployment

## Project Structure & Boundaries

### Complete Project Directory Structure

```text
kotobuddy/
├── README.md
├── .gitignore
├── .editorconfig
├── .env.example
├── docs/
│   └── architecture-notes.md
├── .github/
│   └── workflows/
│       ├── frontend-ci.yml
│       └── backend-ci.yml
├── frontend/
│   ├── package.json
│   ├── package-lock.json
│   ├── next.config.ts
│   ├── tsconfig.json
│   ├── eslint.config.mjs
│   ├── postcss.config.mjs
│   ├── components.json
│   ├── .env.example
│   ├── public/
│   │   └── images/
│   ├── src/
│   │   ├── app/
│   │   │   ├── (marketing)/
│   │   │   │   ├── layout.tsx
│   │   │   │   ├── page.tsx
│   │   │   │   ├── pricing/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── demo/
│   │   │   │       └── page.tsx
│   │   │   ├── (auth)/
│   │   │   │   ├── login/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── register/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── forgot-password/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── reset-password/
│   │   │   │       └── page.tsx
│   │   │   ├── (app)/
│   │   │   │   ├── layout.tsx
│   │   │   │   ├── dashboard/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── reader/
│   │   │   │   │   ├── page.tsx
│   │   │   │   │   └── [sessionId]/
│   │   │   │   │       └── page.tsx
│   │   │   │   ├── library/
│   │   │   │   │   ├── page.tsx
│   │   │   │   │   ├── folders/
│   │   │   │   │   │   └── [folderId]/
│   │   │   │   │   │       └── page.tsx
│   │   │   │   │   └── texts/
│   │   │   │   │       └── [textId]/
│   │   │   │   │           └── page.tsx
│   │   │   │   ├── flashcards/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── review/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── settings/
│   │   │   │       ├── account/
│   │   │   │       │   └── page.tsx
│   │   │   │       └── billing/
│   │   │   │           └── page.tsx
│   │   │   ├── layout.tsx
│   │   │   ├── globals.css
│   │   │   └── favicon.ico
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── reader/
│   │   │   ├── library/
│   │   │   ├── flashcards/
│   │   │   ├── review/
│   │   │   └── billing/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── api/
│   │   │   │   ├── hooks/
│   │   │   │   ├── schemas/
│   │   │   │   └── types.ts
│   │   │   ├── billing/
│   │   │   │   ├── api/
│   │   │   │   ├── hooks/
│   │   │   │   └── types.ts
│   │   │   ├── reader/
│   │   │   │   ├── api/
│   │   │   │   ├── components/
│   │   │   │   ├── hooks/
│   │   │   │   ├── lib/
│   │   │   │   ├── schemas/
│   │   │   │   └── types.ts
│   │   │   ├── library/
│   │   │   │   ├── api/
│   │   │   │   ├── hooks/
│   │   │   │   ├── schemas/
│   │   │   │   └── types.ts
│   │   │   ├── flashcards/
│   │   │   │   ├── api/
│   │   │   │   ├── hooks/
│   │   │   │   └── types.ts
│   │   │   └── review/
│   │   │       ├── api/
│   │   │       ├── hooks/
│   │   │       └── types.ts
│   │   ├── lib/
│   │   │   ├── api-client/
│   │   │   │   ├── http-client.ts
│   │   │   │   ├── errors.ts
│   │   │   │   └── auth-session.ts
│   │   │   ├── config/
│   │   │   │   ├── env.ts
│   │   │   │   └── runtime.ts
│   │   │   ├── query/
│   │   │   │   ├── query-client.ts
│   │   │   │   └── query-keys.ts
│   │   │   ├── utils/
│   │   │   │   ├── datetime.ts
│   │   │   │   ├── strings.ts
│   │   │   │   └── assertions.ts
│   │   │   └── constants/
│   │   │       └── routes.ts
│   │   ├── middleware.ts
│   │   └── tests/
│   │       ├── components/
│   │       ├── features/
│   │       └── e2e/
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .python-version
│   ├── .env.example
│   ├── alembic.ini
│   ├── README.md
│   ├── migrations/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── src/
│   │   └── kotobuddy_api/
│   │       ├── __init__.py
│   │       ├── main.py
│   │       ├── api/
│   │       │   ├── __init__.py
│   │       │   ├── dependencies/
│   │       │   │   ├── auth.py
│   │       │   │   ├── billing.py
│   │       │   │   └── db.py
│   │       │   ├── errors/
│   │       │   │   ├── handlers.py
│   │       │   │   └── models.py
│   │       │   └── v1/
│   │       │       ├── router.py
│   │       │       ├── auth.py
│   │       │       ├── me.py
│   │       │       ├── billing.py
│   │       │       ├── reader.py
│   │       │       ├── texts.py
│   │       │       ├── folders.py
│   │       │       ├── cards.py
│   │       │       ├── reviews.py
│   │       │       └── languages.py
│   │       ├── config/
│   │       │   ├── settings.py
│   │       │   ├── logging.py
│   │       │   └── security.py
│   │       ├── db/
│   │       │   ├── base.py
│   │       │   ├── session.py
│   │       │   └── models/
│   │       │       ├── user.py
│   │       │       ├── session.py
│   │       │       ├── oauth_account.py
│   │       │       ├── subscription.py
│   │       │       ├── stripe_event.py
│   │       │       ├── saved_text.py
│   │       │       ├── folder.py
│   │       │       ├── text_token.py
│   │       │       ├── flashcard.py
│   │       │       ├── review_log.py
│   │       │       └── dictionary_cache.py
│   │       ├── schemas/
│   │       │   ├── auth.py
│   │       │   ├── billing.py
│   │       │   ├── reader.py
│   │       │   ├── texts.py
│   │       │   ├── folders.py
│   │       │   ├── cards.py
│   │       │   └── reviews.py
│   │       ├── repositories/
│   │       │   ├── users.py
│   │       │   ├── sessions.py
│   │       │   ├── subscriptions.py
│   │       │   ├── saved_texts.py
│   │       │   ├── folders.py
│   │       │   ├── text_tokens.py
│   │       │   ├── flashcards.py
│   │       │   ├── review_logs.py
│   │       │   └── dictionary_cache.py
│   │       ├── services/
│   │       │   ├── auth/
│   │       │   │   ├── password_auth.py
│   │       │   │   ├── oauth_google.py
│   │       │   │   ├── password_reset.py
│   │       │   │   └── sessions.py
│   │       │   ├── billing/
│   │       │   │   ├── checkout.py
│   │       │   │   ├── customer_portal.py
│   │       │   │   ├── entitlements.py
│   │       │   │   └── webhooks.py
│   │       │   ├── reader/
│   │       │   │   ├── analysis.py
│   │       │   │   ├── transient_sessions.py
│   │       │   │   └── normalization.py
│   │       │   ├── library/
│   │       │   │   ├── saved_texts.py
│   │       │   │   └── folders.py
│   │       │   ├── flashcards/
│   │       │   │   ├── create.py
│   │       │   │   ├── deduplication.py
│   │       │   │   └── deck_queries.py
│   │       │   ├── reviews/
│   │       │   │   ├── scheduler.py
│   │       │   │   ├── due_cards.py
│   │       │   │   └── answer.py
│   │       │   └── language_engine/
│   │       │       ├── base.py
│   │       │       ├── japanese/
│   │       │       │   ├── engine.py
│   │       │       │   ├── tokenizer.py
│   │       │       │   ├── dictionary.py
│   │       │       │   ├── definitions.py
│   │       │       │   └── normalization.py
│   │       │       └── registry.py
│   │       ├── integrations/
│   │       │   ├── stripe/
│   │       │   │   ├── client.py
│   │       │   │   ├── mappers.py
│   │       │   │   └── signatures.py
│   │       │   ├── neon/
│   │       │   │   └── notes.md
│   │       │   ├── oauth/
│   │       │   │   └── google.py
│   │       │   └── email/
│   │       │       └── sender.py
│   │       ├── middleware/
│   │       │   ├── request_context.py
│   │       │   ├── rate_limit.py
│   │       │   └── security_headers.py
│   │       └── tests/
│   │           ├── unit/
│   │           ├── integration/
│   │           ├── contract/
│   │           └── fixtures/
└── _bmad-output/
    └── planning-artifacts/
        ├── architecture.md
        └── prds/
```

### Architectural Boundaries

**API Boundaries:**
- `frontend` never reads database state directly; it only talks to the backend API.
- All product APIs live under `/api/v1`.
- `auth`, `billing`, `reader`, `library`, `folders`, `cards`, and `reviews` are separate backend route modules.
- FastAPI route handlers only translate HTTP concerns into service calls and response serialization.
- Entitlement checks happen at API dependency or service-entry boundaries, never only in the frontend.

**Component Boundaries:**
- Marketing pages, auth pages, and app pages are separated by route groups in Next.js.
- Feature UI lives under `frontend/src/features/<domain>` and reusable design-system components under `frontend/src/components/ui`.
- Reader interaction state stays inside reader feature hooks and components and does not leak into unrelated global state.
- Dashboard components orchestrate navigation and summary data only; they do not own reader or review business logic.

**Service Boundaries:**
- Backend services are domain-first:
  - `auth`
  - `billing`
  - `reader`
  - `library`
  - `flashcards`
  - `reviews`
  - `language_engine`
- Repositories handle persistence access only.
- Services handle business rules and orchestration.
- Integrations wrap third-party provider behavior and isolate vendor-specific mapping logic.
- The `language_engine` is an internal subsystem, not a generic helper bucket.

### Requirements Mapping to Structure

**FR Group: Public SaaS Access and Monetization**
- Frontend:
  - `frontend/src/app/(marketing)/`
  - `frontend/src/app/(auth)/`
  - `frontend/src/app/(app)/settings/billing/`
  - `frontend/src/features/auth/`
  - `frontend/src/features/billing/`
- Backend:
  - `backend/src/kotobuddy_api/api/v1/auth.py`
  - `backend/src/kotobuddy_api/api/v1/billing.py`
  - `backend/src/kotobuddy_api/services/auth/`
  - `backend/src/kotobuddy_api/services/billing/`
  - `backend/src/kotobuddy_api/integrations/stripe/`

**FR Group: Interactive Japanese Reader**
- Frontend:
  - `frontend/src/app/(app)/reader/`
  - `frontend/src/features/reader/`
  - `frontend/src/components/reader/`
- Backend:
  - `backend/src/kotobuddy_api/api/v1/reader.py`
  - `backend/src/kotobuddy_api/services/reader/`
  - `backend/src/kotobuddy_api/services/language_engine/`

**FR Group: Saved Text Library and Folders**
- Frontend:
  - `frontend/src/app/(app)/library/`
  - `frontend/src/features/library/`
- Backend:
  - `backend/src/kotobuddy_api/api/v1/texts.py`
  - `backend/src/kotobuddy_api/api/v1/folders.py`
  - `backend/src/kotobuddy_api/services/library/`
  - `backend/src/kotobuddy_api/repositories/saved_texts.py`
  - `backend/src/kotobuddy_api/repositories/folders.py`

**FR Group: Flashcards and Reviews**
- Frontend:
  - `frontend/src/app/(app)/flashcards/`
  - `frontend/src/app/(app)/review/`
  - `frontend/src/features/flashcards/`
  - `frontend/src/features/review/`
- Backend:
  - `backend/src/kotobuddy_api/api/v1/cards.py`
  - `backend/src/kotobuddy_api/api/v1/reviews.py`
  - `backend/src/kotobuddy_api/services/flashcards/`
  - `backend/src/kotobuddy_api/services/reviews/`

**FR Group: Platform Foundations**
- Frontend:
  - `frontend/src/lib/api-client/`
  - `frontend/src/lib/query/`
  - `frontend/src/middleware.ts`
- Backend:
  - `backend/src/kotobuddy_api/config/`
  - `backend/src/kotobuddy_api/middleware/`
  - `backend/src/kotobuddy_api/api/dependencies/`
  - `backend/src/kotobuddy_api/db/`

### Boundary Rules for AI Agents

- Never import database models directly into frontend code.
- Never place billing provider calls directly in route handlers.
- Never place tokenization or dictionary logic outside `services/language_engine/` and reader-domain orchestration.
- Never write directly to repositories from unrelated services without going through the owning domain service.
- Never create cross-domain shortcut modules that bypass established boundaries just to reduce file count.
- Shared code must be genuinely cross-domain; otherwise it stays in its owning feature or service.

## Architecture Validation Results

### Coherence Validation ✅

**Decision Compatibility:**
The selected architecture is internally coherent. The split `Next.js + FastAPI + Postgres + Stripe` model aligns with the product's needs and does not introduce conflicting assumptions. The backend-owned session approach fits the chosen backend stack and works cleanly with the REST API model, entitlement enforcement, and server-managed billing logic. The Python backend choice also aligns with the Japanese language-analysis requirements and avoids introducing cross-runtime inconsistency into the core reading workflow.

**Pattern Consistency:**
The implementation patterns support the architectural decisions well. Naming, response formatting, validation boundaries, and service or repository separation all reinforce the domain-oriented backend structure and feature-oriented frontend structure. The patterns reduce the main risks of multi-agent drift: inconsistent naming, inconsistent error shapes, misplaced business logic, and duplicate normalization logic.

**Structure Alignment:**
The project structure supports the architecture cleanly. The frontend route groups separate marketing, auth, and authenticated app surfaces. The backend directory structure preserves explicit domain boundaries for auth, billing, reader, library, flashcards, reviews, and the language engine. Integration points for Stripe, OAuth, email, and infrastructure-managed secrets are accounted for without collapsing external-provider logic into core business modules.

### Requirements Coverage Validation ✅

**Feature Coverage:**
All major PRD feature groups are supported architecturally:
- Public SaaS access and monetization
- Interactive Japanese Reader
- Saved Text Library and Folders
- Flashcards and review scheduling
- Platform and integration foundations

Each feature group now has both frontend and backend structural ownership defined.

**Functional Requirements Coverage:**
All currently defined functional requirements have architectural support. Auth, billing, reader analysis, text persistence, flashcard deduplication, review scheduling, folders, and API versioning all map to concrete service and structural boundaries. No major functional requirement category appears architecturally orphaned.

**Non-Functional Requirements Coverage:**
Security, ownership enforcement, performance-sensitive reader generation, rate limiting, observability, and low-cost deployment are all addressed. The document also covers the distinction between temporary unsaved reader state and durable library state, which is important for both privacy and storage behavior.

### Implementation Readiness Validation ✅

**Decision Completeness:**
The architecture defines the critical stack and platform decisions needed before implementation:
- Backend language and framework
- Frontend framework
- Database and migrations
- Session and auth model
- Billing provider
- Deployment shape
- Language-engine boundary
- Operational integration expectations for real provider accounts

**Structure Completeness:**
The project tree is concrete enough to guide implementation. It defines root-level project layout, frontend and backend boundaries, domain modules, integration modules, and test locations. Requirements are also mapped to the structure so agents have less room to guess incorrectly.

**Pattern Completeness:**
The architecture now specifies naming rules, response format rules, validation rules, boundary rules, logging and event patterns, and state-handling rules. These are sufficient to prevent the most likely implementation conflicts between different AI agents.

### Gap Analysis Results

**Critical Gaps:**
- None identified.

**Important Gaps:**
- Exact dependency version pinning for all core packages is not yet documented in the architecture itself. This is not blocking at the architecture phase, but should be finalized during bootstrap implementation.
- Email provider selection for password reset delivery is left abstract at the integration layer. This is acceptable for architecture, but implementation will need a concrete provider choice.

**Nice-to-Have Gaps:**
- Additional ADR-style notes could be added later for especially sensitive areas like flashcard normalization policy, Stripe webhook reconciliation, and transient reader-session retention semantics.
- A lightweight sequence diagram for the Reader generation path and billing gate could further help implementation agents, but is not required for readiness.

### Validation Issues Addressed

- A workflow-state mismatch was found during validation: step-5 and step-6 content had been discussed but not yet persisted into the architecture file.
- This was corrected before validation completion, so the architecture now reflects the actual agreed decisions and structure.

### Architecture Completeness Checklist

**Requirements Analysis**
- [x] Project context thoroughly analyzed
- [x] Scale and complexity assessed
- [x] Technical constraints identified
- [x] Cross-cutting concerns mapped

**Architectural Decisions**
- [x] Critical decisions documented with versions or current-official selection strategy
- [x] Technology stack fully specified
- [x] Integration patterns defined
- [x] Performance considerations addressed

**Implementation Patterns**
- [x] Naming conventions established
- [x] Structure patterns defined
- [x] Communication patterns specified
- [x] Process patterns documented

**Project Structure**
- [x] Complete directory structure defined
- [x] Component boundaries established
- [x] Integration points mapped
- [x] Requirements to structure mapping complete

### Architecture Readiness Assessment

The architecture is ready to guide implementation by multiple AI agents with a low risk of major structural conflict. The remaining open items are implementation-phase refinements rather than architectural blockers.
