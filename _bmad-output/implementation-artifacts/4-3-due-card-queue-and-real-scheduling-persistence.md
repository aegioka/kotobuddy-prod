---
baseline_commit: 32c3df1
---

# Story 4.3: Due-card queue and real scheduling persistence

Status: review

## Story

As a learner coming back to review,
I want the product to decide which cards are due and update future timing realistically,
so that the review loop reflects an actual spaced-repetition system.

## Acceptance Criteria

1. Given I have flashcards with stored review state, when I request my due queue, then the backend returns cards due for the current user only, and the scheduler uses a real spaced-repetition algorithm target with persisted review state and history.
2. Given I answer a review card with Again, Hard, Good, or Easy, when the backend processes that response, then it updates the flashcard’s review state and due date, and it writes a review log entry for the action.

## Tasks / Subtasks

- [x] Add scheduler state and review-log persistence (AC: 1, 2)
  - [x] Complete the review-log model and persistence layer.
  - [x] Define the initial scheduling algorithm and stored state updates for Again, Hard, Good, and Easy.
- [x] Add due-queue and answer APIs (AC: 1, 2)
  - [x] Add authenticated, entitled due-queue retrieval for the current user.
  - [x] Add answer submission behavior that mutates flashcard schedule state and writes review history.
  - [x] Preserve thin route handlers and normalized errors.
- [x] Add the first Review data flow (AC: 1, 2)
  - [x] Replace the current Review placeholder with data-backed due-queue behavior.
  - [x] Keep the queue logic scoped to the current user only.
- [x] Verify scheduling and persistence end to end (AC: 1, 2)
  - [x] Add backend tests for due selection, answer processing, and review-log writes.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `4.3` was created immediately after `4.2`, and it is the first genuinely scheduler-heavy slice in Epic 4.
- Implemented a lightweight SM-2-style scheduler with persistent flashcard state and per-answer review log history.
- Replaced the Review placeholder with a real due-queue surface backed by authenticated review APIs.
- Verified with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/4-3-due-card-queue-and-real-scheduling-persistence.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260606_2245_add_review_logs.py
- backend/src/kotobuddy_api/api/v1/reviews.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/review_log.py
- backend/src/kotobuddy_api/repositories/flashcards.py
- backend/src/kotobuddy_api/repositories/review_logs.py
- backend/src/kotobuddy_api/schemas/reviews.py
- backend/src/kotobuddy_api/services/reviews/answer.py
- backend/src/kotobuddy_api/services/reviews/due_cards.py
- backend/src/kotobuddy_api/services/reviews/scheduler.py
- backend/src/kotobuddy_api/tests/unit/test_reviews.py
- frontend/src/app/(app)/review/page.tsx
- frontend/src/features/review/api/review-client.ts
- frontend/src/features/review/components/review-page-view.tsx
- frontend/src/features/review/hooks/use-review.ts
- frontend/src/features/review/types.ts
