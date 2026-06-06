---
baseline_commit: 32c3df1
---

# Story 4.3: Due-card queue and real scheduling persistence

Status: ready-for-dev

## Story

As a learner coming back to review,
I want the product to decide which cards are due and update future timing realistically,
so that the review loop reflects an actual spaced-repetition system.

## Acceptance Criteria

1. Given I have flashcards with stored review state, when I request my due queue, then the backend returns cards due for the current user only, and the scheduler uses a real spaced-repetition algorithm target with persisted review state and history.
2. Given I answer a review card with Again, Hard, Good, or Easy, when the backend processes that response, then it updates the flashcard’s review state and due date, and it writes a review log entry for the action.

## Tasks / Subtasks

- [ ] Add scheduler state and review-log persistence (AC: 1, 2)
  - [ ] Complete the review-log model and persistence layer.
  - [ ] Define the initial scheduling algorithm and stored state updates for Again, Hard, Good, and Easy.
- [ ] Add due-queue and answer APIs (AC: 1, 2)
  - [ ] Add authenticated, entitled due-queue retrieval for the current user.
  - [ ] Add answer submission behavior that mutates flashcard schedule state and writes review history.
  - [ ] Preserve thin route handlers and normalized errors.
- [ ] Add the first Review data flow (AC: 1, 2)
  - [ ] Replace the current Review placeholder with data-backed due-queue behavior.
  - [ ] Keep the queue logic scoped to the current user only.
- [ ] Verify scheduling and persistence end to end (AC: 1, 2)
  - [ ] Add backend tests for due selection, answer processing, and review-log writes.
  - [ ] Run backend and frontend verification commands after implementation.

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `4.3` was created immediately after `4.2`, and it is the first genuinely scheduler-heavy slice in Epic 4.

### File List

- _bmad-output/implementation-artifacts/4-3-due-card-queue-and-real-scheduling-persistence.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
