---
baseline_commit: da448eb
---

# Story 2.1: Generate an analyzed reader session from pasted Japanese text

Status: review

## Story

As an entitled learner,
I want to paste Japanese text and generate an analyzed reader session,
so that I can begin studying real material I care about.

## Acceptance Criteria

1. Given I am authenticated and entitled, when I submit Japanese text within the allowed input limit from the Reader, then the backend accepts the request through `/api/v1/reader`, and returns a structured analysis response with a session identifier and token list.
2. Given the current scaffold already contains reader routes, schemas, and a language-engine boundary, when this story is implemented, then the existing scaffold is extended with real reader request and response behavior, and business logic remains outside presentation components and route handlers.
3. Given analysis is in progress or fails, when I stay on the Reader surface, then the UI exposes loading and error states clearly, and my pasted text remains intact for retry.

## Tasks / Subtasks

- [x] Implement the first real backend reader-analysis flow (AC: 1, 2)
  - [x] Replace the current placeholder `/api/v1/reader/analyze` route with a real request/response flow using the existing reader schema contracts.
  - [x] Implement reader-domain orchestration in `services/reader/analysis.py` so route handlers stay thin and delegate to the language-engine boundary.
  - [x] Return a generated session identifier and a non-empty token list for normal Japanese input without coupling route code directly to parser internals.
- [x] Wire the language-engine boundary into the Reader flow without overreaching into later stories (AC: 1, 2)
  - [x] Extend the existing `LanguageEngineRegistry` and Japanese engine path so the reader flow calls the engine through the intended abstraction.
  - [x] Keep the initial token structure compatible with the current frontend reader types and the richer lexical-output work planned for Story `2.2`.
  - [x] Avoid leaking parser-specific logic into frontend components, route handlers, or unrelated utility files.
- [x] Build the first functional Reader submit flow in the frontend (AC: 1, 3)
  - [x] Replace the current static Reader textarea and fake link with a real submit flow that calls the backend and transitions into a reader session page.
  - [x] Preserve pasted text on the Reader surface while loading or after an analysis failure.
  - [x] Show calm loading and error states instead of dropping users into dead-end navigation.
- [x] Render the analyzed session in a minimal but real session view (AC: 1, 3)
  - [x] Load the structured reader result by session identifier or navigation state in a way that works with the current app-shell architecture.
  - [x] Display enough of the analyzed result to prove end-to-end session generation and tokenized output without prematurely implementing the final interactive reading experience from Stories `2.3` and `2.4`.
- [x] Add verification coverage for the first Reader slice (AC: 1, 2, 3)
  - [x] Add backend tests for successful analyze requests, entitlement enforcement, and invalid input behavior.
  - [x] Add frontend verification through lint/build and any focused component or flow coverage that is practical at this stage.
  - [x] Run the available verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story is about creating the first real Reader vertical slice, not finishing the full lexical engine or final interactive reader UX. Stories `2.2` through `2.4` will deepen token quality and presentation.
- Epic 1 already established real auth, entitlement gating, and billing-recovery flows. The Reader now assumes a signed-in, entitled user and should reuse those guards rather than reinventing access checks.
- The existing reader route and frontend surfaces are intentionally scaffold-like. This story should convert them into a working request/response path without collapsing service boundaries.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/reader.py` currently returns `{"status": "not_implemented"}` and already depends on the active-entitlement guard from Story `1.5`.
- `backend/src/kotobuddy_api/schemas/reader.py` already defines `AnalyzeTextRequest`, `ReaderTokenResponse`, and `AnalyzeTextResponse`.
- `backend/src/kotobuddy_api/services/reader/analysis.py` is still a placeholder.
- `backend/src/kotobuddy_api/services/language_engine/base.py` already defines `AnalyzedToken`, `AnalyzedText`, and `LanguageEngine`.
- `backend/src/kotobuddy_api/services/language_engine/japanese/engine.py` currently returns a placeholder `AnalyzedText(session_id="pending", text=text, tokens=[])`.
- `frontend/src/app/(app)/reader/page.tsx` still shows a static textarea and fake `Analyze text` link.
- `frontend/src/app/(app)/reader/[sessionId]/page.tsx` only echoes the session ID and does not load real analysis data yet.
- `frontend/src/features/reader/types.ts` already matches the backend reader response shape at a high level.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reuse the existing entitlement dependency on the reader route.
- Keep API contracts aligned with `AnalyzeTextRequest` and `AnalyzeTextResponse`.
- Preserve the frontend/backend `camelCase` boundary and normalized error shape conventions.
- Keep the first session-generation implementation compatible with later transient-session continuity work in Story `2.4`.

### Architecture Compliance

- Reader request orchestration belongs in `services/reader/analysis.py`, not directly in the FastAPI route.
- Language-specific analysis belongs behind the `language_engine` boundary, not in transport code or frontend code.
- Do not collapse the Reader implementation into generic utility files just because the first version is small.
- Preserve the distinction between this story’s session generation concerns and later stories’ richer lexical enrichment and interactive token UX.

### Library / Framework Requirements

- Reuse the current App Router structure and app-shell layout.
- Reuse the existing reader schema types rather than inventing a second response format.
- Prefer feature-scoped reader API helpers and UI state over global client state.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/reader.py`
  - `backend/src/kotobuddy_api/schemas/reader.py`
  - `backend/src/kotobuddy_api/services/reader/analysis.py`
  - `backend/src/kotobuddy_api/services/language_engine/`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/app/(app)/reader/page.tsx`
  - `frontend/src/app/(app)/reader/[sessionId]/page.tsx`
  - `frontend/src/features/reader/`
- Secondary targets only if needed:
  - `frontend/src/app/globals.css`
  - `frontend/src/lib/query/`
  - `frontend/src/lib/constants/routes.ts`

### Testing Requirements

- Backend coverage matters most here because the first Reader contract is a core product surface.
- At minimum, the implementation should cover:
  - successful analyze request by an entitled user
  - invalid input rejection
  - non-entitled access denial on analyze
  - stable analyze response shape with session ID and tokens
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is cross-stack but should stay centered on the Reader domain and language-engine boundary.
- It should not yet require saved-text persistence, folders, flashcards, review scheduling, or Stripe changes.

### Git Intelligence Summary

- Recent commit pattern:
  - `da448eb feat: implement story 1.6 stripe billing lifecycle`
  - `60bec05 docs: add story 1.6 context`
  - `2ca7467 feat: implement story 1.5 trial gating and entitlements`
- Actionable takeaway:
  - Story `2.1` should treat auth/entitlement and billing as already solved inputs and focus entirely on the first real reader analysis round trip.

### Latest Tech Information

- The Reader route is already behind the entitlement dependency, so successful implementation here should work only for trialing or active users by default.
- The current frontend query/provider setup is already in place, so the Reader can use feature-local fetching/mutation patterns without introducing new global state.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the completed Epic 1 baseline.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD reader scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture reader and language-engine boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX reader expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/reader.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/reader.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reader/analysis.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/base.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/reader/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/reader/[sessionId]/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/types.ts

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Replaced the scaffolded Reader analyze route with a real entitled-only request/response flow that returns a generated session ID, original text, and a non-empty token list through the language-engine boundary.
- Added a lightweight first-pass Japanese tokenizer and updated the Japanese engine to return stable token records without overcommitting to the richer lexical detail planned for Story `2.2`.
- Rebuilt the Reader frontend into a working analyze form and transient session view, preserving pasted text during loading and failure states and storing the returned session in browser session storage.
- Added backend coverage for auth, entitlement, happy-path analysis, and invalid input behavior, and updated the old billing unlock test to match the new Reader contract.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/2-1-generate-an-analyzed-reader-session-from-pasted-japanese-text.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/api/v1/reader.py
- backend/src/kotobuddy_api/schemas/reader.py
- backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
- backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py
- backend/src/kotobuddy_api/services/reader/analysis.py
- backend/src/kotobuddy_api/tests/unit/test_billing.py
- backend/src/kotobuddy_api/tests/unit/test_reader.py
- frontend/src/app/(app)/reader/[sessionId]/page.tsx
- frontend/src/app/(app)/reader/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/reader/api/reader-client.ts
- frontend/src/features/reader/components/reader-analyze-form.tsx
- frontend/src/features/reader/components/reader-session-view.tsx
- frontend/src/features/reader/lib/session-storage.ts
