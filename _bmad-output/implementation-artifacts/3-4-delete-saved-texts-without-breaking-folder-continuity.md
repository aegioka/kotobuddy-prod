---
baseline_commit: 9b5ed36
---

# Story 3.4: Delete saved texts without breaking folder continuity

Status: review

## Story

As a user curating my library,
I want to delete saved texts I no longer need,
so that my archive stays useful without forcing me to delete entire folders.

## Acceptance Criteria

1. Given I own a saved text, when I delete it from the Library or saved-text detail flow, then the saved text is removed from my library views, and the containing folder remains intact unless explicitly emptied by user action later.
2. Given I try to delete a saved text I do not own, when the backend evaluates the request, then it rejects the action through server-side ownership checks, and the UI surfaces a safe failure state.

## Tasks / Subtasks

- [x] Add backend saved-text deletion with ownership enforcement (AC: 1, 2)
  - [x] Add delete behavior for a saved text by ID scoped to `user_id`.
  - [x] Preserve folder records when their texts are deleted.
  - [x] Return normalized errors for foreign or missing saved-text deletion attempts.
- [x] Add a user-facing delete flow (AC: 1)
  - [x] Add a delete action to the saved-text detail view.
  - [x] Redirect the user cleanly after deletion while preserving folder continuity.
  - [x] Invalidate or refresh Library data so removed texts disappear from grouped views.
- [x] Verify deletion behavior end to end (AC: 1, 2)
  - [x] Add backend tests for successful owned deletion and rejected foreign deletion.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Notes

- Story `3.3` made saved texts reopenable through persisted analysis snapshots. Story `3.4` should build on that detail surface rather than inventing a separate library-management UI.
- The key product rule is that folders survive the loss of a text. Empty folders are still valid source containers in v1.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/texts.py` now supports list, create, and get-by-ID behavior, but not deletion.
- `frontend/src/features/library/components/saved-text-study-view.tsx` now provides a natural place to add a delete action for the currently opened saved text.
- `frontend/src/features/library/components/library-page-view.tsx` and `folder-detail-view.tsx` already depend on live Library queries, so mutation invalidation should remove deleted texts cleanly.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Deletion must preserve folder rows while removing the saved text and its associated token data.
- Ownership checks must stay backend-owned for delete behavior.

### Architecture Compliance

- Saved-text deletion belongs in the Library domain.
- Do not fold folder deletion or bulk archive management into this story.

### Library / Framework Requirements

- Reuse TanStack Query invalidation for Library and folder-detail refresh after delete.
- Keep the delete UX direct and explicit without building modal-heavy flows unless necessary.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/texts.py`
  - `backend/src/kotobuddy_api/repositories/saved_texts.py`
  - `backend/src/kotobuddy_api/services/library/saved_texts.py`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/features/library/components/saved-text-study-view.tsx`
  - `frontend/src/features/library/hooks/use-library.ts`
  - `frontend/src/features/library/api/library-client.ts`

### Testing Requirements

- Backend coverage matters most because ownership enforcement and token cleanup are correctness-sensitive.
- At minimum, the implementation should cover:
  - successful owned delete
  - rejected foreign delete
  - folder still present after deleting its last or only saved text
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story completes Epic 3’s core Library continuity loop: save, organize, reopen, and remove.

### Git Intelligence Summary

- Recent commit pattern:
  - `9b5ed36 feat: implement story 3.3 reopen saved analyses`
  - `b4520a7 fix: make inline folder saves atomic`
- Actionable takeaway:
  - Story `3.4` should extend the saved-text detail flow and preserve the grouped folder archive now in place.

### Latest Tech Information

- Story `3.3` completed reopen-by-ID and folder-detail browsing with green backend tests and frontend production build.
- The next safe extension is ownership-enforced deletion with query invalidation.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, the completed Reader epic, and the completed Story `3.1` through `3.3` Library slices.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD library scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture library boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX archive and continuity expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Library baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/library/components/saved-text-study-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/library/components/library-page-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/library/components/folder-detail-view.tsx
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/texts.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/saved_texts.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/library/saved_texts.py

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `3.4` was created immediately after Story `3.3`, so deletion can be layered onto the real saved-text detail and folder archive surfaces.
- Saved-text detail views now include deletion, and successful deletes redirect back into the surviving archive context while preserving folders.
- Backend deletion now enforces saved-text ownership and leaves folder rows intact even when their text count reaches zero.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/3-4-delete-saved-texts-without-breaking-folder-continuity.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/api/v1/texts.py
- backend/src/kotobuddy_api/repositories/saved_texts.py
- backend/src/kotobuddy_api/schemas/texts.py
- backend/src/kotobuddy_api/services/library/saved_texts.py
- backend/src/kotobuddy_api/tests/unit/test_texts.py
- frontend/src/app/globals.css
- frontend/src/features/library/api/library-client.ts
- frontend/src/features/library/components/saved-text-study-view.tsx
- frontend/src/features/library/hooks/use-library.ts
- frontend/src/features/library/types.ts
