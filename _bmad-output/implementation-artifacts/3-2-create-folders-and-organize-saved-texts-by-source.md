---
baseline_commit: d37af77
---

# Story 3.2: Create folders and organize saved texts by source

Status: review

## Story

As a learner reading a book or repeated source,
I want to group saved texts into folders,
so that my library feels like a coherent study archive rather than loose snippets.

## Acceptance Criteria

1. Given I am saving or managing a saved text, when I assign it to an existing folder or create a new folder inline, then the system stores the one-level folder relationship for my account, and the flow does not force me to leave the reading context.
2. Given I open the Library, when folders and saved texts are available, then I can browse folder cards and see the grouped source structure, and the UI supports useful empty states when folders do not yet exist.

## Tasks / Subtasks

- [x] Add durable folder persistence and ownership rules (AC: 1, 2)
  - [x] Create the backend folder data model and migration needed for one-level user-owned folders.
  - [x] Link saved texts to optional folders without breaking existing saved-text records.
  - [x] Preserve backend ownership checks for folder creation, assignment, and list behavior.
- [x] Add the first folder API flows (AC: 1, 2)
  - [x] Add authenticated, entitled folder create and list behavior under `/api/v1/folders`.
  - [x] Add saved-text assignment support so a text can be saved into an existing folder or a newly created folder.
  - [x] Preserve thin route handlers and normalized API errors.
- [x] Extend the Reader-side save flow with inline foldering (AC: 1)
  - [x] Add optional folder selection to the in-context save flow.
  - [x] Support inline folder creation without forcing users into Library first.
  - [x] Keep validation and failure states friendly.
- [x] Upgrade the Library landing page for grouped organization (AC: 2)
  - [x] Add folder cards or grouped sections that make source-based organization visible.
  - [x] Preserve a useful empty state when there are no folders yet.
  - [x] Keep the page compatible with unfoldered texts from Story `3.1`.
- [x] Verify the folder organization slice end to end (AC: 1, 2)
  - [x] Add backend tests for folder creation, assignment, listing, and user scoping.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Notes

- Story `3.1` already established durable saved-text persistence using the analyzed Reader session as the save source. Story `3.2` should build directly on that flow rather than replacing it.
- Folder depth is explicitly one level only in v1. Do not introduce nested folder trees or arbitrary tag systems here.
- The old prototype repository is relevant mainly as a reminder that saved texts are meant to represent coherent reading sources. We should preserve that user-facing behavior, not inherit old storage or UI patterns.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/texts.py` now supports authenticated, entitled create and list behavior for saved texts.
- `backend/src/kotobuddy_api/repositories/saved_texts.py` and `backend/src/kotobuddy_api/services/library/saved_texts.py` now persist analyzed texts plus token snapshots for later reopening.
- `backend/src/kotobuddy_api/api/v1/folders.py` is still a scaffold endpoint and does not yet support real folder behavior.
- `frontend/src/features/reader/components/reader-session-view.tsx` already includes a save-to-library panel with title entry, making it the correct place to add optional folder selection.
- `frontend/src/app/(app)/library/page.tsx` now renders a real saved-text list or empty state, but it does not yet expose grouped source organization.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Keep folder ownership linked to `user_id` on the backend.
- Support unfoldered saved texts and preserve backward compatibility for texts saved before folders exist.
- Keep folder assignment optional during save.

### Architecture Compliance

- Folder persistence belongs in the Library domain (`repositories/folders.py`, `services/library/folders.py`), not in Reader route handlers.
- Reader components can initiate folder-aware save behavior, but creation and assignment remain backend-owned.
- Do not fold reopen behavior or delete behavior into this story beyond what is needed to keep folder organization coherent.

### Library / Framework Requirements

- Reuse the existing saved-text API flow and Reader session save source.
- Reuse TanStack Query patterns already used in billing and the initial Library slice.
- Keep the foldering experience lightweight and in-context rather than modal-heavy.

### File Structure Requirements

- Primary backend update targets:
  - `backend/migrations/versions/`
  - `backend/src/kotobuddy_api/api/v1/folders.py`
  - `backend/src/kotobuddy_api/api/v1/texts.py`
  - `backend/src/kotobuddy_api/db/models/`
  - `backend/src/kotobuddy_api/repositories/folders.py`
  - `backend/src/kotobuddy_api/repositories/saved_texts.py`
  - `backend/src/kotobuddy_api/services/library/`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/features/reader/components/reader-session-view.tsx`
  - `frontend/src/features/library/`
  - `frontend/src/app/(app)/library/page.tsx`

### Testing Requirements

- Backend coverage matters most because folder ownership and text assignment are correctness-sensitive.
- At minimum, the implementation should cover:
  - successful folder creation
  - assigning a saved text to a folder during save
  - listing folders and preserving unfoldered texts
  - user scoping for folder-owned resources
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story expands the Library into a source-organized archive without yet tackling reopen-by-ID or delete flows, which belong to later Epic 3 stories.

### Git Intelligence Summary

- Recent commit pattern:
  - `d37af77 feat: implement story 3.1 saved text library persistence`
  - `c573214 fix: harden api scaffolds and reader safeguards`
- Actionable takeaway:
  - Story `3.2` should preserve the new saved-text slice and layer folder organization onto it incrementally.

### Latest Tech Information

- Story `3.1` established the first durable Library slice with successful backend tests and frontend production build.
- The next safe extension is optional folder relationships plus grouped library display.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, Epic 3 requirements, and the completed saved-text slice from Story `3.1`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD library scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture library boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX archive and continuity expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Library baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/library/page.tsx
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/texts.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/folders.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/saved_texts.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/folders.py

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Story `3.2` was created immediately after Story `3.1`, so foldering can be built against real saved-text persistence rather than placeholder assumptions.
- One-level folders now persist as user-owned Library records, and saved texts can be assigned to existing folders during save.
- The Reader save panel now supports inline folder creation, and the Library landing page now exposes folder cards, grouped texts, and a clear unfoldered section.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/3-2-create-folders-and-organize-saved-texts-by-source.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260606_1900_add_folders.py
- backend/src/kotobuddy_api/api/v1/folders.py
- backend/src/kotobuddy_api/api/v1/texts.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/folder.py
- backend/src/kotobuddy_api/db/models/saved_text.py
- backend/src/kotobuddy_api/repositories/folders.py
- backend/src/kotobuddy_api/repositories/saved_texts.py
- backend/src/kotobuddy_api/schemas/folders.py
- backend/src/kotobuddy_api/schemas/texts.py
- backend/src/kotobuddy_api/services/library/folders.py
- backend/src/kotobuddy_api/services/library/saved_texts.py
- backend/src/kotobuddy_api/tests/unit/test_folders.py
- backend/src/kotobuddy_api/tests/unit/test_texts.py
- backend/src/kotobuddy_api/tests/unit/test_unimplemented_routes.py
- frontend/src/app/globals.css
- frontend/src/features/library/api/library-client.ts
- frontend/src/features/library/components/library-page-view.tsx
- frontend/src/features/library/hooks/use-library.ts
- frontend/src/features/library/types.ts
- frontend/src/features/reader/components/reader-session-view.tsx
