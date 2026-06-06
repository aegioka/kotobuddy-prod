---
baseline_commit: c573214
---

# Story 3.1: Save analyzed texts into the user's library

Status: review

## Story

As a reader studying meaningful content,
I want to save an analyzed text with a title,
so that useful reading sessions become durable study assets.

## Acceptance Criteria

1. Given I have a successfully analyzed reader session, when I choose to save it with a title, then the backend creates a saved-text record associated with my user ID, and it persists the text and analysis data required to reopen it without forced re-analysis.
2. Given I attempt to save text before analysis succeeds, when I trigger the save action, then the system blocks the save gracefully, and explains that only analyzed text can be saved.

## Tasks / Subtasks

- [x] Add durable saved-text persistence for analyzed sessions (AC: 1, 2)
  - [x] Create the backend saved-text data model and migration needed to store the user-owned analyzed text, title, and the token data required for reopening.
  - [x] Add repository and library-service methods for creating a saved text from a successfully analyzed Reader session.
  - [x] Keep user ownership enforced at the backend boundary.
- [x] Add the first save-text API flow (AC: 1, 2)
  - [x] Add authenticated, entitled `/api/v1/texts` create behavior using the existing backend session and entitlement model.
  - [x] Block invalid save attempts where the Reader session payload is incomplete or unanalyzed.
  - [x] Preserve normalized API errors and thin route handlers.
- [x] Add the first save flow to the Reader UI (AC: 1, 2)
  - [x] Add a save action to the Reader session surface that prompts for a title and sends the analyzed session to the backend.
  - [x] Keep the flow inside the reading context instead of forcing the user to detour into Library first.
  - [x] Surface friendly validation and failure copy when save prerequisites are missing.
- [x] Establish the first Library landing behavior for saved texts (AC: 1)
  - [x] Replace the current Library placeholder page with a basic saved-text list or empty state backed by the new persistence flow.
  - [x] Ensure the created saved text can be seen in the Library after a successful save, even if reopen behavior is deepened in later stories.
- [x] Verify the saved-text vertical slice end to end (AC: 1, 2)
  - [x] Add backend tests for successful save behavior, invalid save attempts, and ownership-linked persistence.
  - [x] Run the backend and frontend verification commands after implementation.

## Dev Notes

- Epic 2 already created transient Reader session storage and a complete unsaved reading workflow. Story `3.1` should convert that temporary state into the first durable Library asset.
- Story `3.1` is only about saving analyzed texts, not folders yet. Folder relationships belong to Story `3.2`.
- Reopen detail can stay minimal in this story as long as the saved analysis data required for later reopening is persisted now.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/texts.py` is still a scaffold endpoint and does not yet support create or list behavior.
- `backend/src/kotobuddy_api/repositories/saved_texts.py` and `backend/src/kotobuddy_api/services/library/saved_texts.py` are still placeholders.
- There is currently no saved-text model in `backend/src/kotobuddy_api/db/models/`, so this story needs to establish the first Library persistence layer.
- `frontend/src/features/reader/lib/session-storage.ts` already holds the analyzed Reader session in browser session storage, which is the correct source for the initial save flow.
- `frontend/src/features/reader/components/reader-session-view.tsx` already has the Reader-side context where a save action can live naturally.
- `frontend/src/app/(app)/library/page.tsx` is still a placeholder surface and can be upgraded into the first saved-text list or empty state here.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Persist enough analysis data to reopen later without re-running the reader engine.
- Keep saved texts linked to `user_id` ownership on the backend.
- Preserve the current Reader contract and transient save source rather than forcing re-analysis during save.

### Architecture Compliance

- Saved-text persistence belongs in the Library domain (`repositories/saved_texts.py`, `services/library/saved_texts.py`), not in Reader route handlers.
- Reader components can initiate the save flow, but durable persistence and ownership checks stay backend-owned.
- Do not mix folders into the data shape yet beyond leaving room for them later.

### Library / Framework Requirements

- Reuse the existing backend session and entitlement stack.
- Reuse the current Reader feature and session-storage flow for the save source.
- Keep the Library page intentionally simple in this story; durability matters more than polished archive browsing yet.

### File Structure Requirements

- Primary backend update targets:
  - `backend/migrations/versions/`
  - `backend/src/kotobuddy_api/api/v1/texts.py`
  - `backend/src/kotobuddy_api/db/models/`
  - `backend/src/kotobuddy_api/repositories/saved_texts.py`
  - `backend/src/kotobuddy_api/services/library/saved_texts.py`
  - backend unit tests under `backend/src/kotobuddy_api/tests/unit/`
- Primary frontend update targets:
  - `frontend/src/features/reader/components/reader-session-view.tsx`
  - `frontend/src/features/reader/lib/session-storage.ts`
  - `frontend/src/app/(app)/library/page.tsx`
  - new Library feature files if needed

### Testing Requirements

- Backend coverage matters most because saved-text ownership and persistence are correctness-sensitive.
- At minimum, the implementation should cover:
  - successful save from an analyzed session
  - failed save when the session is incomplete or invalid
  - saved text tied to the authenticated user
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is the first durable Library vertical slice and should stay focused on saved texts only.

### Git Intelligence Summary

- Recent commit pattern:
  - `c573214 fix: harden api scaffolds and reader safeguards`
  - `88edcab feat: implement story 2.5 reader safeguards`
  - `a88654c docs: add story 2.5 context`
- Actionable takeaway:
  - Story `3.1` should treat the Reader as complete enough to produce durable assets now and avoid revisiting Reader-domain parsing or interaction work.

### Latest Tech Information

- The Reader flow is now stable enough to become a Library source.
- Frontend and backend verification loops are healthy, so this is a good point to add the first real persistence beyond auth/billing.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, the completed Reader epic, and the current Library placeholders.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD library scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture library boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX archive and continuity expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Reader and Library baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/lib/session-storage.ts
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/library/page.tsx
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

- Story `3.1` was created after Epic 2 completed the Reader workflow, so analyzed sessions are now a stable source for durable Library saves.
- The Library domain is still mostly placeholder code, making this story the right place to establish the first saved-text model and save flow.
- Saved texts now persist both the raw passage and the token snapshot required to reopen without re-running the reader engine.
- The Reader session view now supports in-context save-to-library with title validation, and the Library landing page now shows a real empty state or saved-text list.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/3-1-save-analyzed-texts-into-the-users-library.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260606_1215_add_saved_texts.py
- backend/src/kotobuddy_api/api/v1/texts.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/saved_text.py
- backend/src/kotobuddy_api/db/models/text_token.py
- backend/src/kotobuddy_api/repositories/saved_texts.py
- backend/src/kotobuddy_api/schemas/texts.py
- backend/src/kotobuddy_api/services/library/saved_texts.py
- backend/src/kotobuddy_api/tests/unit/test_texts.py
- backend/src/kotobuddy_api/tests/unit/test_unimplemented_routes.py
- frontend/src/app/(app)/library/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/library/api/library-client.ts
- frontend/src/features/library/components/library-page-view.tsx
- frontend/src/features/library/hooks/use-library.ts
- frontend/src/features/library/types.ts
- frontend/src/features/reader/components/reader-session-view.tsx
