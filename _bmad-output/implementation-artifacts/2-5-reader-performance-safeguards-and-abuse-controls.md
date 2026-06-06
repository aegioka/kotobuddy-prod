---
baseline_commit: 5b22622
---

# Story 2.5: Reader performance safeguards and abuse controls

Status: review

## Story

As the product owner operating a low-cost SaaS,
I want the reader workflow protected against wasteful or abusive analysis patterns,
so that the product stays responsive and affordable.

## Acceptance Criteria

1. Given a reader analysis request contains repeated lookup targets, when the backend enriches token data, then repeated lookup keys are deduplicated, and the design supports reuse of lookup results within the same analysis session.
2. Given sensitive endpoints such as auth, billing, or analysis are exposed publicly to authenticated traffic, when this story is implemented, then rate limiting and input-size validation are applied at the backend boundary, and logging includes enough request context to support operational diagnosis without exposing secrets.

## Tasks / Subtasks

- [x] Add lookup-result deduplication inside the Reader analysis path (AC: 1)
  - [x] Reuse lexical lookup results for repeated tokens within the same analysis request instead of re-querying dictionary sources each time.
  - [x] Keep deduplication inside the Reader/language-engine backend path rather than pushing it into the frontend.
  - [x] Preserve the current Reader response contract and lexical output quality from Stories `2.1` through `2.4`.
- [x] Implement lightweight backend rate limiting for sensitive endpoints (AC: 2)
  - [x] Replace the current rate-limit placeholder with a real backend boundary mechanism suitable for v1 local and single-instance deployment.
  - [x] Apply limits to auth, billing, and reader analysis routes without breaking the current test and development flows.
  - [x] Return normalized API errors when limits are exceeded.
- [x] Strengthen operational diagnostics without leaking secrets (AC: 2)
  - [x] Ensure throttled or analysis-sensitive requests include request context useful for debugging, such as a request ID and limited route/bucket metadata.
  - [x] Avoid logging raw passwords, reset tokens, OAuth codes, or pasted user text bodies.
- [x] Verify safeguard behavior end to end (AC: 1, 2)
  - [x] Add backend tests for lookup deduplication behavior and rate-limit enforcement on at least one protected route family.
  - [x] Run the backend and frontend verification commands after implementation.

## Dev Notes

- Story `2.5` closes Epic `2`, so it should harden the Reader workflow without changing the core user-facing reading model already delivered in Stories `2.1` through `2.4`.
- The architecture deliberately avoided heavy infrastructure early. A lightweight in-process rate limiter is acceptable for v1 so long as the boundary is explicit and replaceable later.
- Input-size validation already exists in the Reader request schema; this story should preserve and rely on that instead of duplicating it inconsistently.

### Relevant Current State

- `backend/src/kotobuddy_api/services/language_engine/japanese/engine.py` currently performs lexical enrichment token by token and is the right place to deduplicate repeated dictionary lookups inside a single analysis pass.
- `backend/src/kotobuddy_api/middleware/rate_limit.py` is still only a placeholder comment and has not been wired into the app.
- `backend/src/kotobuddy_api/middleware/request_context.py` already assigns a request ID, which can support rate-limit diagnostics and operational logs.
- `backend/src/kotobuddy_api/main.py` already mounts request context and security middleware and is the place where any shared backend-boundary middleware needs to be installed.
- Reader request size is already bounded by `AnalyzeTextRequest` in `backend/src/kotobuddy_api/schemas/reader.py`, so this story should preserve that validation rather than inventing a second reader-size gate elsewhere.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Preserve the existing Reader API contract and current lexical output shape.
- Keep throttling logic backend-owned and route-family aware.
- Avoid introducing Redis or external rate-limit infrastructure at this stage.

### Architecture Compliance

- Lookup deduplication belongs in the backend Reader/language-engine path, not the frontend.
- Rate limiting belongs at the backend boundary, not in client-only UI behavior.
- Logging and diagnostics must remain request-context-aware and must not leak secret or sensitive payload content.

### Library / Framework Requirements

- Reuse the current FastAPI app and middleware structure.
- Reuse the request ID middleware already in place for correlating throttled requests.
- Prefer explicit backend modules over ad hoc inline throttling logic in route handlers.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/services/language_engine/japanese/engine.py`
  - `backend/src/kotobuddy_api/middleware/rate_limit.py`
  - `backend/src/kotobuddy_api/main.py`
  - auth/billing/reader route modules if route-family application is needed
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Frontend changes are not expected unless a surfaced error state needs a minimal follow-up.

### Testing Requirements

- Backend coverage matters most here because this story is about protective behavior and efficiency.
- At minimum, the implementation should cover:
  - repeated lexical lookup reuse within one analysis request
  - rate-limit denial for a sensitive route family
  - stable behavior for normal requests below the limit
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story should stay mostly backend-focused and should not reopen Reader UI decisions already completed in Stories `2.3` and `2.4`.

### Git Intelligence Summary

- Recent commit pattern:
  - `5b22622 feat: implement story 2.4 reader detail continuity`
  - `7690723 docs: add story 2.4 context`
  - `66ce29d feat: implement story 2.3 interactive reader surface`
- Actionable takeaway:
  - Story `2.5` should harden the now-complete Reader vertical slice rather than reshaping the interaction model again.

### Latest Tech Information

- The Reader flow now has real lexical output, inline selection, and transient session continuity, so the last major Epic `2` gap is operational hardening.
- The current backend test loop is healthy and should catch most of this story’s correctness changes without additional external service hookup.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the completed Reader stories through `2.4`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD performance and abuse-control expectations: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture performance and backend-boundary guidance: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- Current backend baseline:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/middleware/rate_limit.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/middleware/request_context.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/main.py

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Replaced the placeholder rate-limit module with a real in-memory backend boundary middleware that protects auth, billing, and reader analysis routes, returns normalized `429` API errors, and emits request-ID-aware warning logs without logging sensitive request bodies.
- Added request-local lexical lookup deduplication inside the Japanese language engine so repeated `(lemma, surface)` pairs reuse their resolved definition work within a single analysis request.
- Added an autouse test reset for the in-memory limiter to keep unit tests isolated, plus new reader tests covering repeated lookup deduplication and reader-analysis throttling behavior.
- Preserved the existing Reader response contract, lexical output, and frontend behavior while hardening the backend cost and abuse posture for the completed Reader vertical slice.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/2-5-reader-performance-safeguards-and-abuse-controls.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/main.py
- backend/src/kotobuddy_api/middleware/rate_limit.py
- backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
- backend/src/kotobuddy_api/tests/conftest.py
- backend/src/kotobuddy_api/tests/unit/test_reader.py
