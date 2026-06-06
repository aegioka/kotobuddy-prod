---
baseline_commit: 4b2b70b
---

# Story 4.4: Calm review-session experience and completion states

Status: review

## Story

As a learner in a study session,
I want a focused one-card-at-a-time review flow,
so that I can complete due reviews without distraction.

## Acceptance Criteria

1. Given I open the Review surface and have due cards, when I progress through a review session, then I am shown one card at a time with Again, Hard, Good, and Easy actions, and the interaction is usable by keyboard as well as pointer.
2. Given I complete all due cards or have none due, when the queue is exhausted, then the UI shows a calm completion or empty state, and it routes me back toward Reader or Flashcards instead of dead-ending.

## Tasks / Subtasks

- [x] Build the focused review-session UI (AC: 1, 2)
  - [x] Convert the Review page from queue list view into a one-card-at-a-time study flow.
  - [x] Reuse the existing review queue data and answer mutation rather than duplicating scheduling logic in the client.
  - [x] Keep the experience calm, reading-first, and lightweight.
- [x] Add keyboard and pointer-friendly answer actions (AC: 1)
  - [x] Support the four answer paths: Again, Hard, Good, Easy.
  - [x] Ensure the active review action can be completed by keyboard without awkward focus traps.
- [x] Add completion and exhausted-queue states (AC: 2)
  - [x] Show a meaningful completion state after the last due card is answered.
  - [x] Route users back toward Reader or Flashcards with clear next actions.
- [x] Verify the review-session experience end to end (AC: 1, 2)
  - [x] Run backend and frontend verification commands after implementation.

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `4.4` builds directly on the real queue and answer endpoints from `4.3`.
- Replaced the queue list view with a focused one-card-at-a-time review session that supports both pointer input and keyboard shortcuts.
- Added calm completion behavior that routes learners back toward Reader or Flashcards instead of dead-ending.
- Verified with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/4-4-calm-review-session-experience-and-completion-states.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- frontend/src/app/globals.css
- frontend/src/features/review/components/review-page-view.tsx
- frontend/src/features/review/hooks/use-review.ts
