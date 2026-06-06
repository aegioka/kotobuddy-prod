---
baseline_commit: cc47c0b
---

# Story 4.2: Browse the flashcard study list

Status: review

## Story

As a learner managing accumulated vocabulary,
I want a flashcard list surface,
so that I can see what I have already chosen to study from my reading.

## Acceptance Criteria

1. Given I have saved flashcards, when I open the Flashcards surface, then I can view my existing study items with the core lexical information needed to recognize them, and the surface is scoped to my account only.
2. Given I have no flashcards yet, when I open the Flashcards surface, then I see an empty state that routes me back toward Reader-based vocabulary collection.

## Tasks / Subtasks

- [x] Tighten the Flashcards list surface around owned study items (AC: 1)
  - [x] Keep the list scoped to the current user only.
  - [x] Show useful lexical fields and source context on each card.
  - [x] Preserve the calm visual style established for the rest of the study surfaces.
- [x] Tighten the empty-state and navigation behavior (AC: 2)
  - [x] Keep the empty state explicit and route users back toward Reader-based collection.
  - [x] Avoid dead-end or placeholder behavior on the page.
- [x] Verify the study-list surface end to end (AC: 1, 2)
  - [x] Confirm backend list scoping remains correct.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Notes

- Story `4.1` already introduced the first real Flashcards page because duplicate-state handling in the Reader needed a trustworthy owned flashcard list to query against.
- Story `4.2` should therefore be treated as a tightening and completion pass over the existing list surface rather than a brand-new vertical slice.

### Relevant Current State

- `frontend/src/features/flashcards/components/flashcards-page-view.tsx` already renders a real list or empty state.
- `backend/src/kotobuddy_api/api/v1/cards.py` and `test_cards.py` already provide and validate user-scoped card listing.
- The list can still be improved with clearer study-context cues and owned-deck polish.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Preserve account scoping and keep the surface simple.

### Architecture Compliance

- Flashcard browsing remains in the Flashcards domain.
- Do not pull review scheduling or answer flows into this story.

### File Structure Requirements

- Primary backend update targets only if needed:
  - `backend/src/kotobuddy_api/api/v1/cards.py`
  - `backend/src/kotobuddy_api/tests/unit/test_cards.py`
- Primary frontend update targets:
  - `frontend/src/features/flashcards/components/flashcards-page-view.tsx`
  - `frontend/src/app/(app)/flashcards/page.tsx`

### Testing Requirements

- At minimum, rerun:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `4.2` was created immediately after `4.1`, but the real first-pass browse surface already exists and just needs tightening.
- The Flashcards page now surfaces study-list counts, due-state messaging, and source links back into the Library when provenance exists.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/4-2-browse-the-flashcard-study-list.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- frontend/src/app/globals.css
- frontend/src/features/flashcards/components/flashcards-page-view.tsx
