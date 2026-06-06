---
baseline_commit: 2bfb4fd
---

# Story 4.1: Create lemma-normalized flashcards from reader tokens

Status: review

## Story

As a learner discovering useful vocabulary while reading,
I want to add a token to my study list as a flashcard,
so that I can review important words later without building a deck from scratch.

## Acceptance Criteria

1. Given I select a token from an analyzed reader session, when I choose Add to Flashcards, then the backend creates a flashcard record tied to my account and the token’s normalized lemma, and it stores the lexical fields and provenance needed for future review.
2. Given I already have a flashcard for the same normalized lemma, when I inspect that token in the Reader, then the Add to Flashcards action is disabled or greyed out, and the UI clearly communicates that the word is already in my study list.

## Tasks / Subtasks

- [x] Add durable flashcard persistence and lemma deduplication (AC: 1, 2)
  - [x] Create or complete the backend flashcard model and migration needed for user-owned saved study items.
  - [x] Use normalized lemma as the duplicate key for a user’s flashcards.
  - [x] Persist the lexical fields and source provenance needed for later review.
- [x] Add the first flashcard API flows (AC: 1, 2)
  - [x] Add authenticated, entitled flashcard create behavior from reader tokens.
  - [x] Add an owned flashcard list or existence-check behavior needed to drive duplicate UI state.
  - [x] Preserve thin route handlers and normalized API errors.
- [x] Add Reader-side add-to-flashcards behavior (AC: 1, 2)
  - [x] Wire the token detail panel action so selected tokens can be saved to the study list.
  - [x] Show the duplicate state clearly when the same lemma is already saved.
  - [x] Keep the interaction in-context without interrupting reading flow.
- [x] Add the first Flashcards landing behavior (AC: 1)
  - [x] Replace the current Flashcards placeholder with a basic owned flashcard list or empty state.
  - [x] Keep the surface calm and useful rather than over-designed at this stage.
- [x] Verify the flashcard creation slice end to end (AC: 1, 2)
  - [x] Add backend tests for successful create, duplicate prevention, and user scoping.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Notes

- The Reader already exposes selected token detail and preserved lemma fields. Story `4.1` should cash in that existing work rather than inventing a second token-selection path.
- Flashcard creation should work from both fresh analyzed sessions and reopened saved analyses when those views use the shared Reader interaction model.

### Relevant Current State

- `frontend/src/features/reader/components/reader-session-view.tsx` already includes a disabled Add to Flashcards action in the token detail panel.
- `frontend/src/features/library/components/saved-text-study-view.tsx` reuses the same inline reader interaction model, making it a second place that will need the same flashcard behavior.
- `backend/src/kotobuddy_api/api/v1/cards.py`, `repositories/flashcards.py`, and `services/flashcards/create.py` are still placeholders.
- `frontend/src/app/(app)/flashcards/page.tsx` is still a placeholder page.
- The language engine already provides lemma-normalized token data, which should be the source of truth for duplicate detection.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Duplicate prevention must be keyed to normalized lemma per user, not surface form.
- Flashcards must remain user-owned and backend-scoped.

### Architecture Compliance

- Flashcard persistence belongs in the Flashcards domain, not in Reader route handlers.
- Reader and reopened-study components can initiate the action, but creation, deduplication, and provenance persistence remain backend-owned.
- Do not pull review scheduling into this story yet.

### Library / Framework Requirements

- Reuse TanStack Query for flashcard list and duplicate-state fetch behavior.
- Reuse the Reader token-detail surfaces already in place.
- Keep the initial Flashcards page simple and ownership-scoped.

### File Structure Requirements

- Primary backend update targets:
  - `backend/migrations/versions/`
  - `backend/src/kotobuddy_api/api/v1/cards.py`
  - `backend/src/kotobuddy_api/db/models/`
  - `backend/src/kotobuddy_api/repositories/flashcards.py`
  - `backend/src/kotobuddy_api/services/flashcards/`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/features/reader/components/reader-session-view.tsx`
  - `frontend/src/features/library/components/saved-text-study-view.tsx`
  - `frontend/src/features/flashcards/`
  - `frontend/src/app/(app)/flashcards/page.tsx`

### Testing Requirements

- Backend coverage matters most because duplicate prevention and user scoping are correctness-sensitive.
- At minimum, the implementation should cover:
  - successful flashcard creation
  - duplicate prevention for the same lemma
  - user-scoped flashcard list or duplicate checks
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story opens Epic 4 by turning the Reader into a true input for the study loop rather than a standalone reading aid.

### Git Intelligence Summary

- Recent commit pattern:
  - `2bfb4fd feat: implement story 3.4 delete saved texts`
  - `9b5ed36 feat: implement story 3.3 reopen saved analyses`
- Actionable takeaway:
  - Story `4.1` should plug directly into the shared Reader token-detail components and preserve the continuity work from Epic 3.

### Latest Tech Information

- Epic 3 now provides save, organize, reopen, and delete library continuity with green backend tests and frontend production builds.
- The next safe extension is converting selected vocabulary into durable study items with lemma-aware duplicate handling.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, the completed Reader epic, and the completed Epic 3 Library flows.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD flashcard scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture flashcard boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX flashcard and review expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `4.1` was created immediately after the Epic 3 audit pass, so flashcard work can build on a stable Reader plus Library foundation.
- Reader and reopened saved-text study views now share a real Add to Flashcards action with lemma-based duplicate-state handling.
- The Flashcards page now lists owned study items, and the backend persists flashcards with lexical fields and source provenance suitable for later review work.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/4-1-create-lemma-normalized-flashcards-from-reader-tokens.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260606_2140_add_flashcards.py
- backend/src/kotobuddy_api/api/v1/cards.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/flashcard.py
- backend/src/kotobuddy_api/repositories/flashcards.py
- backend/src/kotobuddy_api/repositories/saved_texts.py
- backend/src/kotobuddy_api/schemas/cards.py
- backend/src/kotobuddy_api/services/flashcards/create.py
- backend/src/kotobuddy_api/services/flashcards/deck_queries.py
- backend/src/kotobuddy_api/services/flashcards/deduplication.py
- backend/src/kotobuddy_api/tests/unit/test_cards.py
- backend/src/kotobuddy_api/tests/unit/test_unimplemented_routes.py
- frontend/src/app/(app)/flashcards/page.tsx
- frontend/src/features/flashcards/api/flashcards-client.ts
- frontend/src/features/flashcards/components/flashcards-page-view.tsx
- frontend/src/features/flashcards/hooks/use-flashcards.ts
- frontend/src/features/flashcards/types.ts
- frontend/src/features/library/components/saved-text-study-view.tsx
- frontend/src/features/reader/components/reader-session-view.tsx
- frontend/src/features/reader/components/reader-token-detail-panel.tsx
