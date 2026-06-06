---
baseline_commit: 3cd6145
---

# Story 2.3: Natural interactive reading surface with token selection

Status: review

## Story

As an entitled learner,
I want analyzed text rendered as natural prose with subtle interactivity,
so that reading still feels like reading instead of clicking through buttons.

## Acceptance Criteria

1. Given a completed reader session, when the analysis result is rendered, then the text appears in a natural reading layout instead of a button-per-token control grid, and each interactive token is focusable and selectable without breaking reading flow.
2. Given I hover, focus, click, or tap a token, when that token becomes selected, then the UI applies the defined token highlight treatment, and the state transition works on desktop and mobile-capable layouts.

## Tasks / Subtasks

- [x] Replace the temporary token list presentation with an inline reading surface (AC: 1, 2)
  - [x] Update the Reader session rendering so analyzed text appears as natural prose with token-level interactivity rather than a sidebar-only list.
  - [x] Preserve the calm reading layout from the UX spec and keep the current transient-session continuity behavior from Story `2.1`.
  - [x] Keep the Reader session page usable before the detail panel work in Story `2.4` is added.
- [x] Add selection and focus behavior for Reader tokens (AC: 1, 2)
  - [x] Implement a feature-local token selection state for hover, focus, click, and tap interactions.
  - [x] Ensure tokens are keyboard-focusable and visibly selectable without relying on oversized button chrome.
  - [x] Keep selection behavior compatible with the future token-detail panel and flashcard action area from Story `2.4`.
- [x] Extend the Reader data shape only as needed to support inline rendering (AC: 1, 2)
  - [x] If positional metadata is required for reliable prose rendering, add it through the Reader and language-engine boundaries rather than inventing frontend-only parsing.
  - [x] Preserve backward compatibility with the existing Reader session flow and transient storage created in Story `2.1`.
- [x] Verify the reading-surface interaction pass end to end (AC: 1, 2)
  - [x] Run the backend and frontend verification commands after implementation.
  - [x] Add focused frontend coverage where practical for token selection or session rendering behavior.

## Dev Notes

- Story `2.2` just made the lexical output useful. Story `2.3` should convert that useful data into the first genuinely reading-first interaction surface.
- Do not build the full token detail panel yet. Story `2.4` owns the richer side-panel presentation and transient continuity semantics around selected token detail.
- The UX goal here is "interactive prose," not a vocabulary table and not a field of buttons.

### Relevant Current State

- `frontend/src/features/reader/components/reader-session-view.tsx` still renders the session as original text plus a token list in the side panel, which was enough to prove Story `2.1` and Story `2.2` but not enough to satisfy the inline-reading UX requirement.
- `frontend/src/components/reader/reader-shell.tsx` and the Reader page structure already provide the two-column shell that can host a reading area plus a supporting panel.
- `frontend/src/features/reader/lib/session-storage.ts` already keeps the unsaved reader session locally in `sessionStorage`, so this story can focus on rendering and interaction rather than persistence.
- `backend/src/kotobuddy_api/schemas/reader.py` and the current Reader response already provide token metadata, but they do not yet expose explicit text-position metadata if inline reconstruction turns out to need it.
- `backend/src/kotobuddy_api/services/language_engine/japanese/` is now the correct place to add any token-position or segmentation detail if the frontend cannot safely derive it from the current response.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Keep business logic and token segmentation truth out of presentation-only components.
- If this story requires new Reader token metadata, add it through the backend contract instead of performing independent client-side parsing of Japanese text.
- Preserve the `camelCase` frontend API boundary and the current transient reader-session storage pattern.

### Architecture Compliance

- Reader rendering belongs inside the Reader feature and components, not generic app utilities.
- Any additional token segmentation or positioning data must come through the Reader and language-engine boundaries.
- Do not reintroduce a button-per-token UI just because it is easier to wire quickly.
- Keep selection state feature-local; do not introduce a global state library for this story.

### Library / Framework Requirements

- Reuse the existing Reader App Router pages, `ReaderShell`, and feature structure.
- Keep tokens accessible with keyboard focus and sensible semantics even if the visual treatment is custom.
- Prefer clean client-side interaction state and CSS-driven highlight treatment over heavy component abstractions.

### File Structure Requirements

- Primary frontend update targets:
  - `frontend/src/app/(app)/reader/[sessionId]/page.tsx`
  - `frontend/src/components/reader/reader-shell.tsx`
  - `frontend/src/features/reader/components/reader-session-view.tsx`
  - new feature-local Reader components/hooks if needed
  - `frontend/src/app/globals.css`
- Backend targets only if required for token-position support:
  - `backend/src/kotobuddy_api/schemas/reader.py`
  - `backend/src/kotobuddy_api/api/v1/reader.py`
  - `backend/src/kotobuddy_api/services/reader/analysis.py`
  - `backend/src/kotobuddy_api/services/language_engine/japanese/`

### Testing Requirements

- Frontend behavior matters most here because the story is interaction- and layout-centric.
- At minimum, the implementation should cover:
  - natural inline Reader rendering from an analyzed session
  - visible token selection/focus behavior
  - stable fallback behavior when session data is missing
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is frontend-heavy, with backend changes only if token positioning becomes necessary for a clean inline render.
- It should not expand into saved-text persistence, flashcard creation, or review logic.

### Git Intelligence Summary

- Recent commit pattern:
  - `3cd6145 feat: implement story 2.2 lexical reader analysis`
  - `a5fd6ef docs: add story 2.2 context`
  - `2ef34bb feat: implement story 2.1 reader session generation`
- Actionable takeaway:
  - Story `2.3` should preserve the Reader data and session flow now in place and focus on presentation and token selection ergonomics.

### Latest Tech Information

- The frontend Reader flow already builds successfully and now carries useful lexical metadata, so the next value jump is rendering and selection polish rather than more backend lexical work.
- If token-position metadata becomes necessary, the current backend language-engine boundary is already the right place to add it.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the completed Reader stories `2.1` and `2.2`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD reader interaction scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture reader boundaries and frontend patterns: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX reader interaction expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Reader baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-analyze-form.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/lib/session-storage.ts
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/reader.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Extended the Reader token contract with `startIndex` and `endIndex` metadata so inline prose rendering uses backend-owned token boundaries instead of client-side Japanese parsing heuristics.
- Reworked the Reader session into an inline prose surface with subtle interactive token buttons that remain keyboard-focusable and selectable without turning the passage into a control grid.
- Added feature-local token selection behavior for hover, focus, click, and tap interactions, plus a lightweight supporting panel that reflects the currently selected token while keeping the full detail-panel story for `2.4`.
- Kept the existing transient session-storage flow intact so unsaved Reader sessions still reopen cleanly within the active browser session.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/2-3-natural-interactive-reading-surface-with-token-selection.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/api/v1/reader.py
- backend/src/kotobuddy_api/schemas/reader.py
- backend/src/kotobuddy_api/services/language_engine/base.py
- backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
- backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py
- backend/src/kotobuddy_api/tests/unit/test_reader.py
- frontend/src/app/globals.css
- frontend/src/components/reader/reader-shell.tsx
- frontend/src/features/reader/components/reader-inline-prose.tsx
- frontend/src/features/reader/components/reader-session-view.tsx
- frontend/src/features/reader/types.ts
