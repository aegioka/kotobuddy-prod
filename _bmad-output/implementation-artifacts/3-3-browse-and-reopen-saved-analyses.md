---
baseline_commit: 6159c84
---

# Story 3.3: Browse and reopen saved analyses

Status: review

## Story

As a returning user,
I want to browse previously saved texts and reopen them,
so that I can continue a book or revisit prior study context quickly.

## Acceptance Criteria

1. Given I own one or more saved texts, when I open the Library or a Folder detail view, then I see saved-text metadata such as title and timestamps, and I can reopen a saved analysis into the interactive reading experience.
2. Given I try to access a saved text that does not belong to me, when I request it directly by ID, then the backend denies access through ownership enforcement, and no foreign saved-text data is exposed.

## Tasks / Subtasks

- [x] Add saved-text detail retrieval with ownership enforcement (AC: 1, 2)
  - [x] Add backend lookup behavior for a single saved text by ID scoped to `user_id`.
  - [x] Return the persisted analysis snapshot needed to render the interactive reader without re-analysis.
  - [x] Deny direct access to foreign saved texts through normalized backend errors.
- [x] Add folder-detail browsing behavior (AC: 1)
  - [x] Add the first folder detail surface backed by saved-text filtering for the selected folder.
  - [x] Keep the grouped Library view and folder detail view consistent.
- [x] Add reopen flows from Library into study context (AC: 1)
  - [x] Turn saved-text cards into reopen actions.
  - [x] Reuse the interactive reading surface and token detail behavior for reopened texts.
  - [x] Avoid re-running the reader engine when opening a saved analysis.
- [x] Verify reopen and ownership behavior end to end (AC: 1, 2)
  - [x] Add backend tests for successful owned lookup and rejected foreign lookup.
  - [x] Run backend and frontend verification commands after implementation.

## Dev Notes

- Story `3.1` already persisted the raw text plus token snapshot required for reopen, and Story `3.2` added folder relationships. Story `3.3` should cash in that design by opening saved texts directly from persisted data.
- Reopened saved texts should preserve the same calm inline reading experience as live analyzed sessions, but the source of truth is now the saved Library record rather than session storage.
- The original prototype’s functional intent matters here: reopening a saved text should feel like resuming a study document, not just viewing raw pasted text again.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/texts.py` currently supports create and list, but not get-by-ID.
- `backend/src/kotobuddy_api/repositories/saved_texts.py` already persists token rows and can be extended for saved-text detail loading.
- `frontend/src/app/(app)/library/page.tsx` and `frontend/src/features/library/components/library-page-view.tsx` now show folder-aware Library browsing, but saved-text cards are not yet reopen actions.
- `frontend/src/app/(app)/library/texts/[textId]/page.tsx` and `frontend/src/app/(app)/library/folders/[folderId]/page.tsx` are still placeholders.
- `frontend/src/features/reader/components/reader-session-view.tsx` and the Reader shell already define the interaction model worth reusing for reopened saved texts.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reopen behavior must use persisted saved-analysis data rather than re-triggering the live language engine.
- Ownership checks must stay backend-owned for all per-text lookup behavior.

### Architecture Compliance

- Saved-text detail retrieval belongs in the Library domain, not the Reader domain.
- Reopened study rendering can reuse Reader components, but the data contract should come from Library APIs.
- Do not fold delete behavior into this story; that belongs to Story `3.4`.

### Library / Framework Requirements

- Reuse TanStack Query for saved-text and folder-detail fetching.
- Reuse the existing token-detail and inline-reader interaction patterns so reopened texts feel consistent with live analysis.
- Keep route handlers thin and API responses normalized.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/texts.py`
  - `backend/src/kotobuddy_api/repositories/saved_texts.py`
  - `backend/src/kotobuddy_api/services/library/saved_texts.py`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/app/(app)/library/texts/[textId]/page.tsx`
  - `frontend/src/app/(app)/library/folders/[folderId]/page.tsx`
  - `frontend/src/features/library/`
  - reusable Reader-facing components as needed

### Testing Requirements

- Backend coverage matters most because ownership enforcement and snapshot retrieval are correctness-sensitive.
- At minimum, the implementation should cover:
  - successful owned saved-text retrieval
  - rejected foreign saved-text retrieval
  - reopen links visible from Library or folder detail views
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is the point where Library stops being only archival and becomes a true continuity feature for study sessions.

### Git Intelligence Summary

- Recent commit pattern:
  - `6159c84 feat: implement story 3.2 library folders`
  - `d37af77 feat: implement story 3.1 saved text library persistence`
- Actionable takeaway:
  - Story `3.3` should reuse the stored token snapshot and folder structure rather than inventing a second reopen path.

### Latest Tech Information

- Story `3.2` completed folder-aware Library organization with green backend tests and frontend production build.
- The next safe extension is saved-text retrieval by ID and folder-detail browsing.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, the completed Reader epic, and the completed Story `3.1` and `3.2` Library slices.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD library scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture library boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX archive and continuity expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Library and Reader baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/library/texts/[textId]/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/library/folders/[folderId]/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/library/components/library-page-view.tsx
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

- Story `3.3` was created immediately after Story `3.2`, so reopen behavior can extend the real folder-aware library instead of a placeholder archive.
- Saved-text cards and folder cards now reopen into real study routes, and the reopened reader view is driven entirely by persisted saved-analysis data.
- Backend saved-text detail retrieval now enforces ownership by `user_id` and supports folder-filtered listing for folder detail pages.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/3-3-browse-and-reopen-saved-analyses.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/api/v1/texts.py
- backend/src/kotobuddy_api/repositories/saved_texts.py
- backend/src/kotobuddy_api/schemas/texts.py
- backend/src/kotobuddy_api/services/library/saved_texts.py
- backend/src/kotobuddy_api/tests/unit/test_texts.py
- frontend/src/app/(app)/library/folders/[folderId]/page.tsx
- frontend/src/app/(app)/library/texts/[textId]/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/library/api/library-client.ts
- frontend/src/features/library/components/folder-detail-view.tsx
- frontend/src/features/library/components/library-page-view.tsx
- frontend/src/features/library/components/saved-text-study-view.tsx
- frontend/src/features/library/hooks/use-library.ts
- frontend/src/features/library/types.ts
