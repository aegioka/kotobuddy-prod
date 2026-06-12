# Kotobuddy Repository Companion

This document is meant to be your code-reading partner for the current Kotobuddy codebase.

It is also meant to be a learning resource. The goal is not just to tell you where code lives, but to help you understand how a real deployed application is structured and how to reason about it like an engineer.

It explains:

- what the product does
- how the deployed system is split between frontend and backend
- which directories own which responsibilities
- how the main request flows work
- which functions and modules do the real work
- why certain architectural decisions were made

This is not the original product spec. The canonical product intent still lives in:

- `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md`
- `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md`
- `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md`
- `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md`

This companion focuses on the repository as it exists now.

## 0. How To Use This As A Learning Resource

If your goal is to become a better developer, use this document actively instead of reading it once passively.

### First pass: get the map

Read sections 1 through 5 first.

Your goal on the first pass is to understand:

- what the product does
- where frontend work ends and backend work begins
- what a route is
- what a service is
- what a repository is
- what a schema or type is

### Second pass: trace one feature end to end

Pick a single feature and follow it through the stack.

Good first choices:

- sign up
- start trial
- analyze text
- save text
- create flashcard
- submit review answer

For each feature, ask:

1. Where does the user click?
2. Which frontend component handles it?
3. Which frontend API or hook fires?
4. Which backend route receives it?
5. Which service owns the real business logic?
6. Which repository touches the database?
7. How does the result make its way back into the UI?

### Third pass: study the boundaries

As you read each file, ask:

- what layer is this file in?
- what should this file know about?
- what should this file not know about?
- what bug would show up if this file became too responsible?

That is how you start learning architecture rather than just syntax.

### What this codebase is especially good for learning

- full-stack web app layering
- session-based auth
- Stripe and OAuth integration boundaries
- service and repository separation
- how product UX decisions affect data modeling
- how deployed environment bugs influence architecture

### What this codebase is not mainly trying to teach

- distributed systems
- workers and queues
- large-scale caching
- event streaming
- enterprise microservices

It is a strong medium-sized SaaS codebase, which is exactly why it is useful to study.

## 1. What Kotobuddy Is

Kotobuddy is a web application for Japanese learners who want to study their own reading material instead of a fixed content catalog.

The central product loop is:

1. A user signs up or logs in.
2. The account gets trial or paid access.
3. The user pastes Japanese text into the Reader.
4. The backend tokenizes the text, normalizes lemmas/readings, and looks up learner-friendly definitions.
5. The frontend renders the passage as inline clickable tokens.
6. The user can save the analyzed passage into a Library.
7. The user can save vocabulary as lemma-normalized flashcards.
8. The user can review those flashcards with spaced-repetition scheduling.

The codebase is therefore not just “a reader.” It is a small SaaS product with these domains:

- authentication
- sessions
- billing and entitlement
- Japanese language analysis
- saved text library
- flashcard creation and deduplication
- scheduled review
- public marketing and onboarding surfaces

## 2. High-Level Architecture

The app is intentionally split into two deployable halves:

- `frontend/`: Next.js App Router application, deployed to Vercel
- `backend/`: FastAPI application, deployed separately, backed by Neon Postgres

### Runtime shape

```text
Browser
  -> Next.js frontend (www.kotobuddy.com)
    -> Next middleware checks auth/billing for protected routes
    -> Client components call backend API
  -> FastAPI backend (api.kotobuddy.com/api/v1)
    -> session auth
    -> entitlement checks
    -> domain services
    -> Postgres
    -> Google OAuth / Stripe / email integrations
```

### Why it was built this way

- Python was kept for the backend because the original proven language-processing flow depended on Python-native Japanese tooling like Fugashi and IPADic.
- Next.js was used for the frontend because it gives clean public pages, auth pages, and app-shell routes in one project.
- Billing and auth are backend-owned so access control is enforced server-side instead of trusting the browser.
- Saved texts store analyzed token snapshots so reopening a text does not require reparsing and does not depend on session storage.

## 3. Repository Map

### Top-level directories

| Path | Purpose |
|---|---|
| `/Users/dane/dev/kotobuddy/frontend` | Next.js frontend app |
| `/Users/dane/dev/kotobuddy/backend` | FastAPI backend app |
| `/Users/dane/dev/kotobuddy/backend/migrations` | Alembic schema migrations |
| `/Users/dane/dev/kotobuddy/docs` | human-readable companion docs |
| `/Users/dane/dev/kotobuddy/_bmad-output` | planning artifacts, epics, story specs, project context |
| `/Users/dane/dev/kotobuddy/.agents/skills` | BMAD skills used during planning and implementation |

### Frontend structure

| Path | Purpose |
|---|---|
| `frontend/src/app` | App Router routes, layouts, and the backend proxy route |
| `frontend/src/features` | feature-oriented UI, hooks, API wrappers, and types |
| `frontend/src/components` | shared presentational components |
| `frontend/src/lib` | environment helpers, HTTP client, query config, shared utilities |
| `frontend/src/proxy.ts` | route-guard middleware logic |

### Backend structure

| Path | Purpose |
|---|---|
| `backend/src/kotobuddy_api/api` | FastAPI routes, dependencies, and error handlers |
| `backend/src/kotobuddy_api/config` | settings, logging, cookie/security config |
| `backend/src/kotobuddy_api/db` | SQLAlchemy base, sessions, models |
| `backend/src/kotobuddy_api/repositories` | persistence layer per domain |
| `backend/src/kotobuddy_api/services` | business logic per domain |
| `backend/src/kotobuddy_api/integrations` | Google OAuth, Stripe, email |
| `backend/src/kotobuddy_api/middleware` | request context, rate limiting, security headers |
| `backend/src/kotobuddy_api/tests` | unit and integration tests |

## 4. Recommended Reading Order

If you want to understand the codebase quickly, read in this order:

1. `/Users/dane/dev/kotobuddy/docs/repository-companion.md`
2. `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md`
3. `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/main.py`
4. `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/router.py`
5. `/Users/dane/dev/kotobuddy/frontend/src/proxy.ts`
6. `/Users/dane/dev/kotobuddy/frontend/src/app/study-api/[...path]/route.ts`
7. Backend services in this order:
   `auth -> billing -> reader -> library -> flashcards -> reviews`
8. Frontend feature folders in the same order
9. `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/tests/integration/test_learning_loop.py`

That sequence moves from product shell to request plumbing to feature logic to end-to-end behavior.

## 4.1 The Main Architectural Lesson

One of the most important things to learn from this repository is that the same feature appears in different forms at different layers.

Example: “save analyzed text”

- a React component collects user input
- a frontend hook performs a mutation
- an API client sends the HTTP request
- a backend route parses and validates the request shape
- a backend service enforces the business rules
- a repository persists the data
- the database models define what can exist durably

Beginner code usually compresses too many of those responsibilities into one place.

This codebase is valuable because it does not.

## 4.2 Layering Glossary

### Route

Receives HTTP input and turns it into a service call.

Should know:

- request and response schemas
- dependencies like auth and entitlement
- basic orchestration

Should not know:

- low-level SQL
- complex product policy
- UI logic

### Service

Owns business behavior.

Should know:

- product rules
- validation beyond simple schema shape
- workflow sequencing
- how repositories and integrations are coordinated

Should not know:

- JSX
- HTTP presentation details unless necessary

### Repository

Owns database access.

Should know:

- queries
- persistence rules
- row fetching and mutation

Should not know:

- marketing copy
- route redirects
- high-level entitlement policy

### Schema or type

Defines data shape.

Should know:

- fields
- structure
- serialization contract

Should not know:

- how the business process works

### Middleware or dependency

Owns cross-cutting concerns.

Examples:

- auth checks
- rate limiting
- billing gate enforcement
- security headers

Getting comfortable with those boundaries is one of the biggest steps from “I can code” to “I can structure software well.”

## 5. Core Request Flows

### A. Auth flow

1. Frontend auth form submits to `/api/v1/auth/register` or `/api/v1/auth/login`.
2. Backend validates credentials and creates or finds the user.
3. Backend issues a server-side session record and sets an HttpOnly cookie.
4. On registration, the backend automatically starts the user’s trial.
5. Frontend redirects to `/dashboard`.

### B. Google OAuth flow

1. Frontend builds a Google start URL using the backend API origin.
2. Backend signs a short-lived OAuth state payload.
3. Google redirects back to `/api/v1/auth/google/callback`.
4. Backend exchanges the code, fetches the user profile, resolves or links the account, creates a session cookie, and redirects back to the frontend.

### C. Billing gate flow

1. Next middleware (`frontend/src/proxy.ts`) sees a protected route.
2. It checks whether a session cookie exists.
3. If a session exists, it calls backend billing status.
4. If the user is not entitled and the route is a study route, middleware redirects to `/dashboard`.
5. Dashboard and settings then expose trial/checkout/portal actions.

### D. Reader flow

1. User pastes Japanese text in the Reader form.
2. Frontend calls backend `/reader/analyze`.
3. Backend enforces entitlement, tokenizes text, resolves definitions, and returns normalized tokens.
4. Frontend stores the analyzed session in `sessionStorage`.
5. User is routed to `/reader/[sessionId]`.
6. Reader UI reconstructs prose segments and lets the user click tokens.

### E. Library flow

1. A reader session can be saved with a title and optional folder.
2. Backend verifies the token offsets actually match the submitted text.
3. Backend stores raw text plus all token snapshots.
4. Later, the user reopens the saved text and the frontend rebuilds the interactive reader from stored data instead of reparsing.

### F. Flashcard and review flow

1. A selected token can be saved as a flashcard.
2. Backend deduplicates by normalized lemma per user.
3. Review queue returns due cards.
4. Answering a review updates due date, ease factor, interval, review count, and lapse count.
5. Review history is persisted separately in `review_logs`.

## 5.1 Feature-By-Feature Trace Walkthroughs

This section is the most useful one when you want to understand a feature as a developer.

Instead of describing the system by layer, it describes the system by user action.

Use each trace like this:

1. Open the first frontend file in the trace.
2. Follow the function names in order.
3. Keep asking: “what is input here, what is output here, and what layer am I in?”

### Feature Trace: create a flashcard from a reader word

This is the exact flow for:

`click reader word -> token detail opens -> click Add to Flashcards -> flashcard row is stored -> Flashcards tab shows the saved card`

#### Step 1: the reader token becomes selected

Start in:

- `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-inline-prose.tsx`
- `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx`
- `/Users/dane/dev/kotobuddy/frontend/src/features/library/components/saved-text-study-view.tsx`

What happens:

- `ReaderInlineProse()` renders each token as a button.
- Clicking a token calls `onSelectToken(token.id)`.
- In `ReaderSessionView()` or `SavedTextStudyView()`, that updates `selectedTokenId`.
- The selected token is then looked up from `session.tokens`.
- That selected token is passed into `ReaderTokenDetailPanel()`.

What to learn:

- the prose component does not know how flashcards work
- it only knows how to report “this token was selected”
- that is good component separation

#### Step 2: the token detail panel prepares the flashcard action

Go to:

- `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-token-detail-panel.tsx`

Important function:

- `ReaderTokenDetailPanel()`
- inside it, `handleAddFlashcard()`

What happens:

- the component reads the currently selected `token`
- it also loads the user’s existing flashcards with `useFlashcards()`
- it computes `hasFlashcard` by checking whether any existing flashcard lemma matches `token.lemma`
- if the word is already saved, the add button is disabled
- if not, clicking the button calls `handleAddFlashcard()`

Payload assembled on the frontend:

- `lemma: token.lemma`
- `surface: token.surface`
- `reading: token.reading`
- `partOfSpeech: token.partOfSpeech`
- `definition: token.definition`
- `sourceTextId`
- `sourceTitle`

Why this matters:

- the UI is already enforcing lemma-first behavior before the request ever leaves the browser
- the user sees base-form vocabulary, while still preserving the encountered surface form separately

#### Step 3: the frontend mutation sends the request

Follow:

- `/Users/dane/dev/kotobuddy/frontend/src/features/flashcards/hooks/use-flashcards.ts`
- `/Users/dane/dev/kotobuddy/frontend/src/features/flashcards/api/flashcards-client.ts`
- `/Users/dane/dev/kotobuddy/frontend/src/lib/api-client/http-client.ts`

Call chain:

1. `ReaderTokenDetailPanel.handleAddFlashcard()`
2. `useCreateFlashcard().mutateAsync(...)`
3. `createFlashcard(payload)`
4. `httpClient("/cards", { method: "POST", body: JSON.stringify(payload) })`

What to notice:

- the React component does not call `fetch` directly
- the hook owns cache invalidation
- the API client owns the HTTP call
- `httpClient()` owns shared concerns like cookies and error parsing

That separation is a strong frontend pattern.

#### Step 4: the backend route receives the flashcard request

Now jump to:

- `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/cards.py`

Important function:

- `create_card()`

What happens here:

1. auth is enforced with `require_authenticated_user_id`
2. entitlement is enforced with `require_active_entitlement`
3. if `source_text_id` is present, the route verifies the saved text actually belongs to the current user
4. the route delegates the real flashcard creation to `create_flashcard(...)`
5. after the service succeeds, the route commits the session and returns the saved card payload

What to learn:

- the route does request-level orchestration
- it does not contain the real deduplication or persistence rules

#### Step 5: backend service applies business rules

Open:

- `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/flashcards/create.py`
- `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/flashcards/deduplication.py`

Important functions:

- `validate_flashcard_payload()`
- `create_flashcard()`
- `normalize_flashcard_lemma()`
- `ensure_flashcard_not_exists()`

What happens:

1. payload is validated to ensure lemma, surface, and part of speech exist
2. deduplication runs through `ensure_flashcard_not_exists()`
3. deduplication checks by `lemma` and `user_id`
4. if a duplicate exists, the backend raises `flashcard_exists`
5. if not, the service asks the repository to create the row
6. the service returns a `FlashcardSnapshot`

Why this matters:

- even though the frontend disables duplicate adds, the backend still enforces the rule
- that is what keeps the rule trustworthy

#### Step 6: the repository writes the database row

Open:

- `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/flashcards.py`
- `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/flashcard.py`

Important function:

- `FlashcardRepository.create()`

Fields persisted in the `flashcards` table:

- `id`
- `user_id`
- `lemma`
- `surface`
- `reading`
- `part_of_speech`
- `definition`
- `source_text_id`
- `source_title`
- `due_at`
- `last_reviewed_at`
- `ease_factor`
- `interval_days`
- `review_count`
- `lapses`
- `created_at`

What is important about those fields:

- `lemma` is the study identity
- `surface` preserves how the word appeared in the source text
- `source_text_id` links back to the saved text when available
- `source_title` is stored redundantly on purpose so the card still has source context even if the saved text is later deleted
- review-related fields are created immediately so the same row can later participate in SRS without needing another model

#### Step 7: the response comes back to the frontend

The backend returns a `FlashcardSummary`, which comes back through:

1. `httpClient()`
2. `createFlashcard()`
3. `useCreateFlashcard()`
4. `ReaderTokenDetailPanel.handleAddFlashcard()`

Then:

- `useCreateFlashcard()` invalidates the flashcard query
- `useFlashcards()` refetches when needed
- the detail panel now sees `hasFlashcard === true`
- the add button becomes disabled
- the Flashcards page can now show the new card

#### Step 8: the Flashcards tab renders the saved card

Open:

- `/Users/dane/dev/kotobuddy/frontend/src/features/flashcards/components/flashcards-page-view.tsx`

What happens:

- `useFlashcards()` loads `/cards`
- the page iterates through `data.items`
- each card shows:
  - `lemma`
  - `surface`
  - `reading`
  - `partOfSpeech`
  - `definition`
  - `sourceTitle`
  - `dueAt`
  - `createdAt`

This is why the flashcard you created in the Reader becomes visible in the Flashcards tab without a full page reload.

#### Flashcard flow summary

```text
ReaderInlineProse token click
  -> ReaderSessionView / SavedTextStudyView selectedTokenId
    -> ReaderTokenDetailPanel
      -> useCreateFlashcard
        -> createFlashcard API client
          -> httpClient POST /cards
            -> api/v1/cards.create_card
              -> services/flashcards/create.create_flashcard
                -> services/flashcards/deduplication.ensure_flashcard_not_exists
                  -> repositories/flashcards.create
                    -> flashcards table
            -> response returns
      -> flashcard query invalidates
        -> Flashcards tab shows saved card
```

### Feature Trace: save an analyzed text to the Library

This is the exact flow for:

`analyze text -> click Save text -> title/folder submitted -> saved text row + tokens stored -> Library shows saved analysis`

Trace path:

- `frontend/src/features/reader/components/reader-session-view.tsx`
- `frontend/src/features/library/hooks/use-library.ts`
- `frontend/src/features/library/api/library-client.ts`
- `backend/src/kotobuddy_api/api/v1/texts.py`
- `backend/src/kotobuddy_api/services/library/saved_texts.py`
- `backend/src/kotobuddy_api/repositories/saved_texts.py`
- `backend/src/kotobuddy_api/db/models/saved_text.py`
- `backend/src/kotobuddy_api/db/models/text_token.py`

What is actually saved:

- the raw original text
- the user-facing title
- optional folder relationship
- every analyzed token with:
  - `surface`
  - `lemma`
  - `reading`
  - `part_of_speech`
  - `definition`
  - `start_index`
  - `end_index`
  - `token_order`

Why that design matters:

- reopening a saved text does not depend on session storage
- reopening a saved text does not require rerunning the parser
- the Library is storing a frozen analysis snapshot, not just raw source text

Important business-rule checkpoint:

- `validate_saved_text_payload()` verifies that token offsets and surfaces actually match the submitted text
- this prevents fake or corrupted token payloads from being stored

### Feature Trace: reopen a saved text and continue studying

This is the exact flow for:

`click saved text in Library -> fetch saved analysis -> render as interactive prose -> click token -> add flashcard from reopened text`

Trace path:

- `frontend/src/features/library/components/library-page-view.tsx`
- `frontend/src/features/library/components/saved-text-study-view.tsx`
- `frontend/src/features/library/hooks/use-library.ts`
- `backend/src/kotobuddy_api/api/v1/texts.py -> get_text()`
- `backend/src/kotobuddy_api/services/library/saved_texts.py -> get_saved_text_detail()`

What to notice:

- reopening a saved text builds a `ReaderAnalysis`-like object from database data
- it does not call the analyze endpoint again
- the reopened text uses the same `ReaderInlineProse` and `ReaderTokenDetailPanel` components as a fresh reader session

That is a strong reuse pattern: one reading UI, two data sources.

### Feature Trace: answer a review card

This is the exact flow for:

`open Review -> flip card -> click Good/Again/Hard/Easy -> scheduling updates -> review log written -> queue changes`

Trace path:

- `frontend/src/features/review/components/review-page-view.tsx`
- `frontend/src/features/review/hooks/use-review.ts`
- `frontend/src/features/review/api/review-client.ts`
- `backend/src/kotobuddy_api/api/v1/reviews.py`
- `backend/src/kotobuddy_api/services/reviews/answer.py`
- `backend/src/kotobuddy_api/services/reviews/scheduler.py`
- `backend/src/kotobuddy_api/repositories/review_logs.py`
- `backend/src/kotobuddy_api/repositories/flashcards.py`

What gets updated when a review answer is submitted:

- `due_at`
- `last_reviewed_at`
- `interval_days`
- `ease_factor`
- `review_count`
- `lapses`

What gets persisted separately:

- a `review_logs` row recording the before/after scheduling values

Why that matters:

- the flashcard stores current SRS state
- the review log stores history

That is a clean modeling split.

### Feature Trace: register and receive trial access

This is the exact flow for:

`submit register form -> account created -> trial started -> session issued -> dashboard access unlocked`

Trace path:

- `frontend/src/features/auth/components/local-auth-form.tsx`
- `frontend/src/features/auth/api/auth-client.ts`
- `backend/src/kotobuddy_api/api/v1/auth.py -> register()`
- `backend/src/kotobuddy_api/services/auth/password_auth.py`
- `backend/src/kotobuddy_api/services/billing/entitlements.py -> start_trial()`
- `backend/src/kotobuddy_api/services/auth/sessions.py -> issue_session()`

What gets created in one registration:

- `users` row
- `subscriptions` row in `trialing` state
- `sessions` row with hashed token
- session cookie in the response

Why it is split this way:

- account creation
- entitlement creation
- session issuance

are three separate responsibilities, even though they happen in one user-visible flow

## 6. Backend Deep Dive

Before reading the backend files, keep this mental model in mind:

```text
HTTP request
  -> route
    -> dependency checks
    -> service
      -> repository or integration
        -> database or external provider
```

If you lose track of a backend file, ask where it sits in that chain.

## 6.1 App Boot and Configuration

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/main.py`

This is the backend entrypoint.

| Symbol | What it does |
|---|---|
| `settings = get_settings()` | loads environment-backed configuration once |
| `configure_logging()` | initializes logging before app boot |
| `app = FastAPI(...)` | creates the FastAPI application |
| `app.add_middleware(...)` | registers request context, rate limiting, security headers, and CORS |
| `register_exception_handlers(app)` | standardizes API error responses |
| `app.include_router(api_router, prefix="/api/v1")` | mounts all versioned API routes |
| `healthcheck()` | simple health endpoint used by deployment probes |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/config/settings.py`

This file defines the app’s configuration contract through `Settings`.

Important fields:

- `frontend_url`: canonical frontend origin
- `cors_origins`: allowed browser origins
- `database_url`: SQLAlchemy async database connection string
- `session_secret`: HMAC secret for sessions and password reset tokens
- `secure_cookies`: whether cookies should be marked secure
- `google_client_id` and `google_client_secret`
- `stripe_secret_key`, `stripe_price_id`, `stripe_webhook_secret`

Key functions:

| Symbol | What it does |
|---|---|
| `Settings.validate_production_frontend_url()` | explicitly rejects localhost frontend URLs in production |
| `Settings.cors_origins_list` | converts comma-separated env config into a list |
| `get_settings()` | memoizes settings with `lru_cache` so the same config object is reused |

This validation exists because the project had a real-world failure mode where production redirects were incorrectly trying to go back to localhost.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/config/security.py`

This file computes cookie behavior.

| Symbol | What it does |
|---|---|
| `SessionCookieConfig` | structured cookie settings object |
| `derive_cookie_domain()` | chooses the right cookie domain, stripping `www` in production |
| `get_session_cookie_config()` | produces final cookie settings for auth routes and dependencies |

## 6.2 API Composition and Error Handling

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/router.py`

This file composes the versioned API surface.

Mounted route groups:

- `/auth`
- `/me`
- `/billing`
- `/reader`
- `/texts`
- `/folders`
- `/cards`
- `/reviews`
- `/languages`

This is a clean domain boundary file. It should stay thin.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/errors/handlers.py`

This file centralizes API errors.

| Symbol | What it does |
|---|---|
| `ApiError` | custom typed exception carrying `code`, `message`, `status_code`, and optional `details` |
| `register_exception_handlers()` | converts exceptions into normalized JSON responses |

The frontend depends on this error shape. That is why form errors and billing errors can display meaningful messages.

## 6.3 Auth, Sessions, and Current User

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/dependencies/auth.py`

| Symbol | What it does |
|---|---|
| `require_authenticated_user_id()` | reads session cookie, resolves active session, and returns `user_id` or raises `401 auth_required` |

This is the root dependency for all protected backend routes.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/auth.py`

This file owns all auth routes and the session-cookie response behavior.

Developer lesson:

- this is a good example of a route file that does real orchestration without swallowing all the business logic
- the helper functions at the top exist because auth needs consistent cookie and redirect handling everywhere

Key helper functions:

| Symbol | What it does |
|---|---|
| `set_session_cookie()` | writes the auth cookie using centralized cookie config |
| `clear_session_cookie()` | deletes the auth cookie |
| `build_auth_session_response()` | builds the standard login/register JSON payload |
| `build_frontend_auth_redirect()` | builds a safe frontend redirect for OAuth success/failure |
| `derive_frontend_base_url()` | carefully derives the correct frontend origin from request headers, config, or `api.` host mapping |

Route handlers:

| Symbol | What it does |
|---|---|
| `register()` | creates local account, auto-starts trial, issues session |
| `login()` | authenticates local account, backfills initial billing if needed, issues session |
| `google_start()` | redirects to Google OAuth or to a safe retry path if Google is unavailable |
| `google_callback()` | finishes Google auth, links or creates account, starts or restores billing state, issues session, redirects to frontend |
| `logout()` | invalidates the current session record and clears cookie |
| `forgot_password()` | initiates password reset email flow |
| `complete_password_reset()` | validates reset token, rotates password hash, invalidates all sessions |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/password_auth.py`

This file is the local-email/password service layer.

| Symbol | What it does |
|---|---|
| `normalize_email()` | lowercases and trims email addresses |
| `normalize_display_name()` | trims display name and collapses empty values to `None` |
| `hash_password()` | hashes passwords using `pwdlib` recommended settings |
| `verify_password()` | verifies passwords against stored hash |
| `register_local_account()` | prevents duplicate emails and creates local user |
| `authenticate_local_account()` | verifies credentials and rejects invalid login attempts |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/sessions.py`

This file owns backend session issuance and validation.

| Symbol | What it does |
|---|---|
| `IssuedSession` | return object containing raw token, expiry, and DB record |
| `normalize_utc_datetime()` | normalizes datetimes into UTC |
| `hash_session_token()` | HMAC-hashes raw session token before DB storage |
| `build_session_expiration()` | computes expiration time |
| `issue_session()` | creates a random token, hashes it, stores it, and returns the raw value for the cookie |
| `invalidate_session()` | removes one session by token |
| `resolve_active_session()` | fetches session by hashed token and rejects expired sessions |

The key design choice here is that plaintext session tokens are never stored in the database.

Developer lesson:

- this is a practical security pattern worth remembering
- even if the session table leaked, raw reusable session tokens would not

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/password_reset.py`

This file owns the full password reset lifecycle.

| Symbol | What it does |
|---|---|
| `IssuedPasswordResetToken` | reset-token result object |
| `hash_reset_secret()` | HMAC-hashes the secret fragment stored in DB |
| `sign_reset_token_body()` | signs token payload |
| `build_signed_reset_token()` | builds `token_id.secret.signature` reset token |
| `parse_signed_reset_token()` | validates structure and signature |
| `build_reset_expiration()` | computes expiration time |
| `coerce_utc()` | normalizes datetimes for expiration checks |
| `issue_password_reset_token()` | creates DB record and signed token |
| `request_password_reset()` | quietly no-ops for unknown or Google-only users, creates reset token for local users, sends email |
| `reset_password()` | validates token, updates password hash, marks token used, invalidates existing sessions |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/oauth_google.py`

This file is the backend-side Google OAuth orchestration layer.

| Symbol | What it does |
|---|---|
| `OAuthStatePayload` | signed state payload structure |
| `_sign_state()` | signs OAuth state body |
| `_urlsafe_b64encode()` / `_urlsafe_b64decode()` | serializes state safely |
| `sanitize_redirect_to()` | prevents unsafe redirect paths |
| `sanitize_frontend_origin()` | validates that frontend origin is a real origin, not an arbitrary URL |
| `sanitize_entry()` | constrains entrypoint to `login` or `register` |
| `build_oauth_state()` | creates the short-lived signed OAuth state payload |
| `parse_oauth_state()` | validates and expires OAuth state |
| `build_google_start_url()` | wraps integration-layer URL construction |
| `OAuthCallbackOutcome` | callback result contract |
| `handle_google_callback()` | exchanges code and fetches Google profile |
| `resolve_google_user()` | finds existing OAuth link, links Google to a local account by email, or creates a new user |
| `GoogleUserResolution` | return object describing resolved user and whether it was newly created |

This file is especially important because it contains the logic that keeps OAuth redirects on the real deployed frontend instead of accidentally pointing to localhost.

Developer lesson:

- deployment bugs are architecture bugs too
- once auth crosses domains, redirects and origins need explicit validation, not casual assumptions

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/me.py`

| Symbol | What it does |
|---|---|
| `current_user()` | returns basic signed-in user identity |
| `current_user_settings()` | returns settings-facing account data including auth providers and whether password login exists |

## 6.4 Billing and Entitlement

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/dependencies/billing.py`

| Symbol | What it does |
|---|---|
| `require_active_entitlement()` | requires both auth and active study access before a route can continue |

Study routes depend on this, which is why Reader, Library, Flashcards, and Review are gated even after plain login.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/billing.py`

| Symbol | What it does |
|---|---|
| `billing_status()` | returns current access snapshot |
| `activate_trial()` | starts a trial when eligible |
| `cancel_billing_access()` | cancels a non-Stripe trial directly from the app |
| `create_checkout()` | returns Stripe Checkout redirect URL |
| `create_customer_portal()` | returns Stripe Customer Portal redirect URL |
| `stripe_webhook()` | verifies webhook signature and reconciles Stripe events |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/entitlements.py`

This file is the source of truth for “can this user access the app?”

| Symbol | What it does |
|---|---|
| `BillingSnapshot` | normalized billing state object returned to routes |
| `_status_is_expired()` | converts old active records into effective expired state when end date has passed |
| `snapshot_subscription()` | converts DB subscription row to API-facing billing state |
| `get_billing_snapshot()` | fetches current billing state |
| `ensure_initial_billing_state()` | backfills a trial subscription for old users missing a subscription row |
| `require_entitlement()` | raises a typed `403` if access is inactive |
| `start_trial()` | starts a 7-day trial, once only |
| `cancel_access()` | ends active trial access immediately when no Stripe customer exists |

Developer lesson:

- billing is not just payment flow
- billing state becomes product-access state, so the entitlement layer deserves its own logic

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/checkout.py`

| Symbol | What it does |
|---|---|
| `create_checkout_redirect()` | creates a Stripe Checkout session, recovers from stale Stripe customer IDs, and returns hosted URL |

This file exists because production had a real failure case where a stored Stripe customer reference could become stale.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/customer_portal.py`

| Symbol | What it does |
|---|---|
| `create_customer_portal_redirect()` | opens Stripe’s customer portal, clears stale customer references when Stripe says the customer no longer exists |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/webhooks.py`

Key responsibilities:

- idempotent Stripe event processing
- subscription lookup by Stripe customer or subscription id
- applying canonical subscription state updates to the database
- recording processed event ids to avoid double-processing

The webhook path is critical for production billing truth. Checkout success alone does not grant confidence; webhook reconciliation does.

## 6.5 Reader and Language Engine

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/reader.py`

| Symbol | What it does |
|---|---|
| `analyze_text()` | entitled reader endpoint that returns analyzed text plus token array |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reader/analysis.py`

| Symbol | What it does |
|---|---|
| `analyze_reader_text()` | dispatches to the language engine registry, then stamps a session id onto the result |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/base.py`

Important abstractions:

- `AnalyzedToken`
- `AnalyzedText`
- `LanguageEngine`

This lets reader routes depend on an interface instead of hard-coding Japanese-specific logic into the route handler.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/registry.py`

Important abstraction:

- `LanguageEngineRegistry`

Its job is to resolve the correct engine implementation by language code. Today that is Japanese, but the architecture leaves room for future expansion.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py`

| Symbol | What it does |
|---|---|
| `ParsedJapaneseToken` | token structure after MeCab/Fugashi parsing |
| `get_tagger()` | lazily caches the Fugashi tagger configured with IPADic |
| `tokenize_japanese_text()` | tokenizes text, skips symbol-only tokens, computes start/end offsets, normalizes lemma/reading/POS |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/normalization.py`

Important responsibilities:

- normalize lemma into base form
- normalize reading
- convert MeCab POS fragments into learner-facing labels

This normalization layer is why flashcards and token details can consistently show lemma-first data.

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/dictionary.py`

Important responsibilities:

- load the Jamdict dictionary instance
- look up entries by lemma or surface form

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/definitions.py`

Important responsibility:

- convert raw dictionary entries into concise learner-friendly definitions

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/engine.py`

| Symbol | What it does |
|---|---|
| `JapaneseLanguageEngine.analyze_text()` | tokenizes input, deduplicates dictionary lookups via in-memory cache per request, and returns `AnalyzedText` |
| `JapaneseLanguageEngine._resolve_definition()` | caches definitions by lookup key so repeated lemmas do not repeatedly hit the dictionary |

This definition cache is one of the deliberate performance safeguards added because the original prototype’s generate step could bottleneck badly.

Developer lesson:

- performance work often starts with avoiding repeated work
- small request-scope caches can be more valuable than larger infrastructure changes

## 6.6 Library and Saved Text Continuity

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/texts.py`

| Symbol | What it does |
|---|---|
| `list_texts()` | returns current user’s saved texts, optionally filtered by folder |
| `create_text()` | validates folder choice and saves analyzed text snapshot |
| `get_text()` | returns full saved text plus stored tokens |
| `delete_text()` | removes saved text without deleting folder |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/folders.py`

| Symbol | What it does |
|---|---|
| `list_folders()` | lists one-level folders for current user |
| `create_folder_route()` | creates a folder |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/library/folders.py`

| Symbol | What it does |
|---|---|
| `FolderSnapshot` | API-facing folder summary |
| `validate_folder_name()` | prevents blank folder names |
| `create_folder()` | creates a user-owned folder |
| `list_folders()` | returns folder summaries with text counts |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/library/saved_texts.py`

This file is one of the most important architecture decisions in the codebase.

The product stores:

- the original text
- the normalized analyzed tokens
- token order
- offsets
- definitions

That means reopening a saved text does not require a fresh parser run.

| Symbol | What it does |
|---|---|
| `SavedTextSnapshot` | list-view summary |
| `SavedTextTokenSnapshot` | stored token payload |
| `SavedTextDetailSnapshot` | full saved-text detail result |
| `DeletedSavedTextSnapshot` | delete response payload |
| `validate_saved_text_payload()` | ensures only real analyzed text can be saved by validating token offsets and surfaces against raw text |
| `save_analyzed_text()` | persists text and token snapshot |
| `list_saved_texts()` | returns saved text summaries |
| `get_saved_text_detail()` | loads one saved text with ordered tokens |
| `delete_saved_text()` | removes a saved text safely |
| `require_owned_folder_id()` | enforces folder ownership |
| `resolve_folder_assignment()` | supports either existing folder selection or inline folder creation, but never both |

This file is where continuity is enforced. It turns “temporary reader output” into “durable study object.”

Developer lesson:

- data modeling is product design
- storing token snapshots costs more than storing raw text only, but it buys faster reopen behavior and better continuity

## 6.7 Flashcards

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/cards.py`

| Symbol | What it does |
|---|---|
| `list_cards()` | lists current user’s flashcards |
| `create_card()` | creates a flashcard and resolves source title if saved text is referenced |
| `delete_card()` | deletes one flashcard |
| `delete_all_cards()` | deletes all flashcards for the current user |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/flashcards/create.py`

| Symbol | What it does |
|---|---|
| `FlashcardSnapshot` | API-facing flashcard summary |
| `validate_flashcard_payload()` | rejects empty lemma/surface/POS payloads |
| `create_flashcard()` | deduplicates by lemma, stores flashcard, and returns normalized snapshot |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/flashcards/deduplication.py`

| Symbol | What it does |
|---|---|
| `normalize_flashcard_lemma()` | current lemma normalization step before dedupe |
| `ensure_flashcard_not_exists()` | prevents duplicate flashcards for the same user and lemma |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/flashcards/deck_queries.py`

| Symbol | What it does |
|---|---|
| `list_flashcards()` | returns flashcards as service-layer snapshots |

The key business rule here is that the app studies lemma/base-form vocabulary, not each encountered conjugated surface form as separate cards.

## 6.8 Review Scheduling

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/reviews.py`

| Symbol | What it does |
|---|---|
| `due_reviews()` | returns the due queue |
| `answer_review()` | records a review answer and returns updated flashcard scheduling state |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reviews/due_cards.py`

| Symbol | What it does |
|---|---|
| `ReviewCardSnapshot` | review-facing flashcard state |
| `snapshot_flashcard()` | converts DB flashcard into review snapshot |
| `list_due_cards()` | returns due cards for current user |

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reviews/scheduler.py`

This file contains the core spaced-repetition math.

| Symbol | What it does |
|---|---|
| `ReviewResponse` | allowed answers: `again`, `hard`, `good`, `easy` |
| `ReviewScheduleUpdate` | full before/after scheduling snapshot |
| `_normalize_interval_days()` | guards against invalid intervals |
| `_normalize_ease_factor()` | guards minimum ease factor |
| `calculate_schedule_update()` | computes new due date, interval, ease, review count, and lapse count from a review answer |

Current behavior:

- `again`: reset to 1 day and reduce ease
- `hard`: low growth and reduce ease
- `good`: moderate growth
- `easy`: faster growth and raise ease

Developer lesson:

- this file is a good place to practice reading state transitions
- ask yourself what changes after each answer and why that makes sense pedagogically

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reviews/answer.py`

| Symbol | What it does |
|---|---|
| `ReviewAnswerSnapshot` | return payload after answering |
| `submit_review_answer()` | validates ownership, computes schedule update, writes review log, updates flashcard state |

## 6.9 Repositories and Persistence

Repositories are intentionally simple. They should:

- fetch and persist data
- not own high-level product decisions
- not absorb route concerns

### Core repositories

| File | Key methods |
|---|---|
| `repositories/users.py` | `get_by_email`, `get_by_id`, `create_local_user`, `create_user`, `update_password_hash` |
| `repositories/sessions.py` | `create_session`, `get_by_token_hash`, `delete_by_token_hash`, `delete_by_id`, `delete_by_user_id` |
| `repositories/subscriptions.py` | `get_by_user_id`, `get_by_stripe_customer_id`, `get_by_stripe_subscription_id`, `create_for_user`, `update_status`, `update_stripe_fields` |
| `repositories/oauth_accounts.py` | provider-link lookup and creation |
| `repositories/password_reset_tokens.py` | create token, look up token, mark used |
| `repositories/folders.py` | create folder, fetch owned folder, list folders with text counts |
| `repositories/saved_texts.py` | create saved text plus tokens, list saved texts, get saved text detail, delete saved text, get source title |
| `repositories/flashcards.py` | create flashcard, dedupe lookup, list flashcards, list due cards, fetch owned card, delete one, delete all |
| `repositories/review_logs.py` | persist answer history |
| `repositories/stripe_events.py` | idempotent Stripe event recording |

## 6.10 Database Models

The current core tables are reflected in migrations and SQLAlchemy models:

| Model | Purpose |
|---|---|
| `User` | account record |
| `Session` | hashed session tokens |
| `PasswordResetToken` | one-time reset flow |
| `OAuthAccount` | Google account links |
| `Subscription` | trial/subscription state plus Stripe ids |
| `SavedText` | stored reading passages |
| `TextToken` | persisted analyzed token snapshots per saved text |
| `Folder` | one-level library grouping |
| `Flashcard` | saved vocabulary item and review state |
| `ReviewLog` | immutable answer history |
| `StripeEvent` | processed webhook ids for idempotency |

Migration files show the evolution of the schema in implementation order:

- `20260605_1818_create_auth_tables.py`
- `20260605_1848_add_password_reset_tokens.py`
- `20260605_1910_add_oauth_accounts.py`
- `20260605_2005_add_subscriptions.py`
- `20260605_2045_add_stripe_subscription_fields.py`
- `20260606_1215_add_saved_texts.py`
- `20260606_1900_add_folders.py`
- `20260606_2140_add_flashcards.py`
- `20260606_2245_add_review_logs.py`

## 7. Frontend Deep Dive

Before reading the frontend, keep this mental model in mind:

```text
page.tsx
  -> feature view component
    -> hooks
      -> API client
        -> backend
```

Most App Router page files are intentionally thin. The real UI behavior usually lives under `frontend/src/features`.

## 7.1 Frontend Boot, Route Guards, and API Plumbing

### `/Users/dane/dev/kotobuddy/frontend/src/proxy.ts`

This is the frontend route-guard layer.

Developer lesson:

- frontend route protection is mostly a UX concern, not the final security boundary
- the backend still decides real access, but the frontend decides whether to send the user to login, dashboard, or a page they can actually use

Key behaviors:

- protects `/dashboard`, `/reader`, `/library`, `/flashcards`, `/review`, `/settings`
- redirects unauthenticated users to `/login`
- checks backend billing status when a session cookie exists
- redirects non-entitled users away from study routes and back to `/dashboard`
- redirects signed-in users away from `/login` and `/register`

Important symbols:

| Symbol | What it does |
|---|---|
| `fetchBillingStatus()` | calls backend billing status during middleware checks |
| `proxy()` | route guard logic for auth and entitlement |
| `config.matcher` | chooses which routes middleware should run on |

### `/Users/dane/dev/kotobuddy/frontend/src/app/study-api/[...path]/route.ts`

This file is a generic server-side proxy from Next.js to the backend API.

| Symbol | What it does |
|---|---|
| `buildBackendUrl()` | resolves backend URL from request and dynamic path |
| `copyRequestHeaders()` | forwards allowed request headers |
| `copyResponseHeaders()` | forwards allowed response headers |
| `proxyToBackend()` | performs the fetch and streams the backend response through Next |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | all delegate to `proxyToBackend()` |

This route is useful if you want a same-origin app-facing backend path, though most client calls currently target the backend API origin directly through `httpClient`.

### `/Users/dane/dev/kotobuddy/frontend/src/lib/config/env.ts`

This file is the browser-side API-origin resolver.

| Symbol | What it does |
|---|---|
| `getEnv()` | fetches env var with fallback |
| `trimTrailingSlash()` | normalizes URL strings |
| `isLocalHostname()` | distinguishes localhost from deployed hosts |
| `deriveApiOriginFromWindow()` | derives `api.<domain>/api/v1` from current browser location when possible |
| `resolveBrowserApiBaseUrl()` | chooses safe runtime API base URL |
| `env.sessionCookieName` | exposes frontend-visible cookie name for middleware checks |

This file is one of the main protections against localhost leakage in production.

### `/Users/dane/dev/kotobuddy/frontend/src/lib/server/backend-api-base-url.ts`

This file performs similar logic on the server side for Next route handlers and middleware.

| Symbol | What it does |
|---|---|
| `getConfiguredApiBaseUrl()` | parses configured API base URL |
| `resolveBackendApiBaseUrl()` | derives deployed backend origin from current request host when env config is local or absent |

### `/Users/dane/dev/kotobuddy/frontend/src/lib/api-client/http-client.ts`

| Symbol | What it does |
|---|---|
| `httpClient()` | common fetch wrapper that includes cookies, parses JSON errors, and throws typed `ApiClientError` objects |

This is why most feature code stays relatively clean. The feature layer does not need to reimplement fetch, cookie handling, or error parsing.

Developer lesson:

- a good shared HTTP client is one of the highest-leverage frontend abstractions in a real app
- once this layer is solid, feature code becomes dramatically easier to reason about

## 7.2 App Router Layouts and Pages

Most `page.tsx` files are intentionally thin route entrypoints that mount feature components.

Important route groups:

| Path group | Purpose |
|---|---|
| `src/app/(marketing)` | landing, demo, pricing |
| `src/app/(auth)` | login, register, forgot-password, reset-password |
| `src/app/(app)` | authenticated dashboard, reader, library, flashcards, review, settings |

The pages themselves mainly wire route params and render feature views. The real behavior lives in `src/features`.

## 7.3 Auth UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/auth/api/auth-client.ts`

| Symbol | What it does |
|---|---|
| `registerLocalAccount()` | POST `/auth/register` |
| `loginLocalAccount()` | POST `/auth/login` |
| `requestPasswordReset()` | POST `/auth/forgot-password` |
| `completePasswordReset()` | POST `/auth/reset-password` |
| `logoutLocalSession()` | POST `/auth/logout` |
| `buildGoogleSignInUrl()` | builds Google start URL against resolved backend API origin |

### `/Users/dane/dev/kotobuddy/frontend/src/features/auth/components/local-auth-form.tsx`

This is the main local auth UI component.

| Symbol | What it does |
|---|---|
| `normalizeFieldName()` | maps backend validation field names into frontend field keys |
| `getFieldErrors()` | extracts field-level validation errors from typed API errors |
| `buildAuthRoute()` | preserves `redirectTo` between auth screens |
| `getOauthErrorMessage()` | maps OAuth query params into user-facing messages |
| `LocalAuthForm()` | renders Google button, email/password fields, and handles register/login submission |

Related auth UI files:

- `forgot-password-form.tsx`
- `reset-password-form.tsx`
- `logout-button.tsx`
- `auth-shell.tsx`

## 7.4 Billing UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/billing/hooks/use-billing-status.ts`

| Symbol | What it does |
|---|---|
| `useBillingStatus()` | cached billing status query |
| `useStartTrial()` | trial-start mutation with billing cache invalidation |
| `useCancelBillingAccess()` | trial-cancel mutation with billing cache invalidation |
| `useCreateCheckoutSession()` | checkout mutation |
| `useCreateCustomerPortalSession()` | Stripe portal mutation |

### `/Users/dane/dev/kotobuddy/frontend/src/features/billing/components/dashboard-access-panel.tsx`

This is the dashboard gatekeeper component.

Responsibilities:

- shows loading, unavailable, locked, and active-access states
- prompts trial start when needed
- routes into Reader after trial activation

### `/Users/dane/dev/kotobuddy/frontend/src/features/billing/components/billing-settings-panel.tsx`

This is the explicit billing-management page.

Responsibilities:

- show access state
- open Stripe checkout
- open Stripe portal
- allow trial cancellation when no Stripe customer exists
- explain post-checkout return states

## 7.5 Account Settings UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/account/hooks/use-account-settings.ts`

| Symbol | What it does |
|---|---|
| `useAccountSettings()` | loads settings-facing account payload |
| `useRequestPasswordResetForCurrentUser()` | sends password reset email to current user |

### `/Users/dane/dev/kotobuddy/frontend/src/features/account/components/account-settings-panel.tsx`

This file is the real self-service account surface.

Key responsibilities:

- show email, display name, provider connections, and join date
- expose password reset for local accounts
- expose billing state and Stripe portal links
- allow trial cancellation directly in-app
- expose logout

Helper functions:

| Symbol | What it does |
|---|---|
| `formatDate()` | human-readable date formatting |
| `describeAuthMethod()` | summarizes whether the account uses password, Google, or both |
| `AccountSettingsPanel()` | renders the full settings UI |

## 7.6 Reader UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-analyze-form.tsx`

| Symbol | What it does |
|---|---|
| `ReaderAnalyzeForm()` | collects pasted text, calls analyze endpoint, stores session locally, routes to `/reader/[sessionId]` |

### `/Users/dane/dev/kotobuddy/frontend/src/features/reader/lib/session-storage.ts`

| Symbol | What it does |
|---|---|
| `getStorageKey()` | session storage key for reader analysis |
| `getSelectedTokenKey()` | session storage key for selected token |
| `saveReaderSession()` | persists unsaved analyzed reader session in browser session storage |
| `loadReaderSession()` | restores reader session |
| `saveSelectedTokenId()` | persists selected token id |
| `loadSelectedTokenId()` | restores selected token id |

This is intentionally only for unsaved reader sessions. Durable storage happens through Library save endpoints.

### `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-inline-prose.tsx`

| Symbol | What it does |
|---|---|
| `buildSegments()` | reconstructs alternating plain-text and token segments from offsets |
| `ReaderInlineProse()` | renders prose with clickable token buttons and selected-token styling |

The pointer/focus/click behavior here is what fixed the earlier “hover loses selection” problem.

### `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-token-detail-panel.tsx`

| Symbol | What it does |
|---|---|
| `ReaderTokenDetailPanel()` | shows lemma-first token details and creates flashcards from the selected token |

Important behavior:

- base form is shown prominently
- “Seen as” preserves the surface form separately
- add-to-flashcards is disabled when the lemma already exists

### `/Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx`

This is the main interactive reader session screen.

Responsibilities:

- load analyzed session from session storage
- restore selected token
- allow saving analyzed text into Library
- support inline folder creation during save
- render Reader shell, interactive prose, and token detail panel

Developer lesson:

- this is a useful React file to study because it coordinates UI state and async state without trying to own backend business logic

## 7.7 Library UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/library/hooks/use-library.ts`

| Symbol | What it does |
|---|---|
| `useSavedTexts()` | lists saved texts, optionally by folder |
| `useSavedText()` | loads one saved text |
| `useFolders()` | loads folder list |
| `useCreateSavedText()` | save-text mutation plus library cache invalidation |
| `useCreateFolder()` | folder-creation mutation |
| `useDeleteSavedText()` | deletion mutation plus cache cleanup |

### `/Users/dane/dev/kotobuddy/frontend/src/features/library/components/library-page-view.tsx`

Responsibilities:

- show folders
- group texts by folder
- show unfoldered texts
- show empty and error states

### `/Users/dane/dev/kotobuddy/frontend/src/features/library/components/saved-text-study-view.tsx`

Responsibilities:

- reopen saved text as an interactive reader session
- allow flashcard creation from reopened texts
- delete saved text safely
- preserve folder continuity after delete

## 7.8 Flashcards UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/flashcards/hooks/use-flashcards.ts`

| Symbol | What it does |
|---|---|
| `useFlashcards()` | loads flashcard list |
| `useCreateFlashcard()` | create-card mutation |
| `useDeleteFlashcard()` | single-delete mutation, invalidates flashcards and review |
| `useDeleteAllFlashcards()` | bulk-delete mutation, invalidates flashcards and review |

### `/Users/dane/dev/kotobuddy/frontend/src/features/flashcards/components/flashcards-page-view.tsx`

Responsibilities:

- show lemma-first flashcards
- show reading, POS, source, due state, and definition
- confirm before deleting one card
- confirm before deleting all cards

## 7.9 Review UI

### `/Users/dane/dev/kotobuddy/frontend/src/features/review/hooks/use-review.ts`

| Symbol | What it does |
|---|---|
| `useReviewQueue()` | loads due review queue |
| `useSubmitReviewAnswer()` | submits rating and invalidates flashcard cache |

### `/Users/dane/dev/kotobuddy/frontend/src/features/review/components/review-page-view.tsx`

This is the interactive Anki-style review screen.

Key responsibilities:

- load due cards
- track answered cards in the current session
- show a front/back card
- flip on click or keyboard
- submit `again`, `hard`, `good`, `easy`
- show completion state

Helper functions:

| Symbol | What it does |
|---|---|
| `formatDateTime()` | date display helper |
| `getKeyboardRating()` | maps keyboard shortcuts to review ratings |

Notable React choice:

- it uses `useEffectEvent`, which fits the project’s modern React direction and avoids stale closure problems in keyboard handlers.

Developer lesson:

- this component is a strong example of separating display state, mutation state, derived queue state, and keyboard behavior instead of mashing them into one vague state object

## 8. Tests and Verification Strategy

### `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/tests/integration/test_learning_loop.py`

This is the best single file for understanding the intended product loop.

It proves:

- registration works
- trial activates automatically
- reader analysis works
- saving analyzed text works
- library listing works
- flashcard creation works
- review queue works
- answering review updates state
- settings endpoint works

### Unit test coverage

There are focused test files for:

- `test_auth.py`
- `test_billing.py`
- `test_billing_stripe.py`
- `test_reader.py`
- `test_texts.py`
- `test_folders.py`
- `test_cards.py`
- `test_reviews.py`

These are worth reading if you want the clearest statement of expected behavior per domain.

## 9. Architectural Decisions That Matter

### 1. Python stayed the backend language for a reason

The original working tokenization/parsing path was already proven in Python. Reusing that ecosystem lowered risk and kept the language-analysis core stable.

### 2. Sessions are backend-owned

The browser never gets to define entitlement or trust itself with bearer tokens. Cookie + session-record auth keeps the server in control.

### 3. Billing is treated as access control, not just checkout UI

The product gate is not visual only. Backend routes require entitlement, and frontend route guards mirror that state.

### 4. Saved texts persist analyzed tokens, not just raw text

This avoids reparsing on reopen, preserves continuity, and makes the Library act like a durable reading archive.

### 5. Flashcards are lemma-first

The product studies vocabulary as normalized base forms rather than every encountered inflection.

### 6. Middleware and API-origin resolution were hardened because deployment errors were real

Several helpers in both frontend and backend exist specifically to stop production from pointing back to localhost or falling apart when deployed under `www.` and `api.` domains.

## 10. Common Engineering Patterns This Repo Demonstrates

### Pattern: thin routes, thicker services

You will see this across the backend.

Why it matters:

- routes stay easy to scan
- business rules stay testable
- product behavior is easier to reuse and reason about

### Pattern: typed contracts at the edges

You will see:

- Pydantic schemas in the backend
- TypeScript types in frontend feature folders

Why it matters:

- request and response shape is explicit
- debugging gets easier because contracts are visible

### Pattern: cache invalidation close to mutations

You will see this in the React Query hooks.

Why it matters:

- writes reliably refresh dependent UI state
- components stay focused on rendering instead of refetch choreography

### Pattern: derived state over duplicated state

Examples:

- visible review cards are derived from the queue minus answered ids
- selected token state is checked against the session before reuse
- dashboard messaging is derived from billing status

Why it matters:

- less stale UI
- fewer contradictory states

### Pattern: user ownership checks everywhere

You will see `user_id` scoping throughout repositories and services.

Why it matters:

- this is one of the most important habits in any multi-user application
- many serious bugs are “wrong user can see wrong data” bugs, not syntax errors

## 11. Where To Look For Specific Questions

| Question | Start here |
|---|---|
| Why is a route redirecting me? | `frontend/src/proxy.ts` |
| Why is the app calling the wrong backend URL? | `frontend/src/lib/config/env.ts` and `frontend/src/lib/server/backend-api-base-url.ts` |
| How is login implemented? | `backend/src/kotobuddy_api/api/v1/auth.py` and `services/auth/*` |
| How does trial access work? | `backend/src/kotobuddy_api/services/billing/entitlements.py` |
| How does Stripe checkout or portal work? | `backend/src/kotobuddy_api/services/billing/checkout.py` and `customer_portal.py` |
| How does Google sign-in stay on the real deployed frontend? | `backend/src/kotobuddy_api/api/v1/auth.py` and `services/auth/oauth_google.py` |
| How is Japanese text tokenized? | `services/language_engine/japanese/tokenizer.py` |
| Where are definitions attached? | `services/language_engine/japanese/engine.py` |
| Why can saved texts reopen without re-analysis? | `services/library/saved_texts.py` and `frontend/src/features/library/components/saved-text-study-view.tsx` |
| Why are flashcards base-form oriented? | `services/flashcards/create.py`, `deduplication.py`, and `reader-token-detail-panel.tsx` |
| How does spaced repetition update? | `services/reviews/scheduler.py` |

## 12. Practical Study Exercises

If you want to use this repository as active practice, these are strong exercises:

### Exercise 1: trace registration end to end

Read:

- `frontend/src/features/auth/components/local-auth-form.tsx`
- `frontend/src/features/auth/api/auth-client.ts`
- `backend/src/kotobuddy_api/api/v1/auth.py -> register()`
- `backend/src/kotobuddy_api/services/auth/password_auth.py`
- `backend/src/kotobuddy_api/services/billing/entitlements.py -> start_trial()`
- `backend/src/kotobuddy_api/services/auth/sessions.py`

Goal:

- explain why registration, trial activation, and session issuance are separate concerns even though they happen in one flow

### Exercise 2: trace reader analysis end to end

Read:

- `frontend/src/features/reader/components/reader-analyze-form.tsx`
- `frontend/src/features/reader/api/reader-client.ts`
- `backend/src/kotobuddy_api/api/v1/reader.py`
- `backend/src/kotobuddy_api/services/reader/analysis.py`
- `backend/src/kotobuddy_api/services/language_engine/japanese/*`

Goal:

- explain where tokenization ends and learner-facing enrichment begins

### Exercise 3: trace saved text reopening

Read:

- `frontend/src/features/reader/components/reader-session-view.tsx`
- `frontend/src/features/library/hooks/use-library.ts`
- `backend/src/kotobuddy_api/api/v1/texts.py`
- `backend/src/kotobuddy_api/services/library/saved_texts.py`
- `frontend/src/features/library/components/saved-text-study-view.tsx`

Goal:

- explain why the app reopens from stored analyzed tokens instead of rerunning the parser

### Exercise 4: trace a review answer

Read:

- `frontend/src/features/review/components/review-page-view.tsx`
- `frontend/src/features/review/hooks/use-review.ts`
- `backend/src/kotobuddy_api/api/v1/reviews.py`
- `backend/src/kotobuddy_api/services/reviews/answer.py`
- `backend/src/kotobuddy_api/services/reviews/scheduler.py`

Goal:

- explain exactly which flashcard fields change after `again`, `hard`, `good`, and `easy`

### Exercise 5: propose one refactor without writing code

Pick a feature and write down:

- which layer looks too heavy
- what responsibility seems misplaced
- where you would move it
- what regression risk that move might create

That is a very senior-engineer habit.

## 13. Practical “How To Read This Repo” Advice

- When you see a `page.tsx`, assume it is mostly a route wrapper.
- The real frontend behavior almost always lives in `frontend/src/features/<domain>/`.
- The real backend behavior almost always lives in `backend/src/kotobuddy_api/services/<domain>/`.
- If you need storage logic, look in `repositories/`.
- If you need request/response contracts, look in `schemas/` and frontend `types.ts`.
- If you need truth about intended behavior, read tests before making assumptions.

## 14. If You Open A New Codex Chat Later

A new chat in the same folder will not automatically have perfect memory of this entire conversation.

It can inspect the same repository and docs, but it does not inherit this thread’s full working memory by default.

If you want a new chat to get up to speed quickly, point it at:

1. `/Users/dane/dev/kotobuddy/docs/repository-companion.md`
2. `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md`
3. `/Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md`
4. `/Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/tests/integration/test_learning_loop.py`

That combination gives it product intent, architecture, implementation breakdown, and a concrete end-to-end behavior reference.
