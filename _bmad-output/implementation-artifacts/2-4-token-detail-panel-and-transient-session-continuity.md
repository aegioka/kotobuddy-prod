---
baseline_commit: 66ce29d
---

# Story 2.4: Token detail panel and transient session continuity

Status: review

## Story

As a learner reading an analyzed passage,
I want token detail to open beside my text and persist through the active session,
so that I can inspect vocabulary without losing study context.

## Acceptance Criteria

1. Given I select a token in a reader session, when the detail panel opens, then it shows lemma, surface form, reading, part of speech, learner-friendly definition, and the flashcard action area, and the information is presented in a calm side-panel or stacked-mobile layout consistent with the UX spec.
2. Given the text has not been explicitly saved to the Library, when I continue interacting during the active session, then the backend may keep transient reader-session state for short-lived continuity, and that unsaved state is not treated as durable library content.

## Tasks / Subtasks

- [x] Upgrade the selected-token panel into the first real detail workbench (AC: 1)
  - [x] Expand the current lightweight selected-token summary into a structured detail panel showing surface form, lemma, reading, part of speech, and learner-friendly definition with clearer hierarchy.
  - [x] Add the first flashcard action area to the panel in a way that is visually real now, even if actual flashcard persistence is deferred to Epic `4`.
  - [x] Preserve the calm reading-desk presentation and mobile stacking behavior from the UX plan.
- [x] Persist token inspection state through the active unsaved session (AC: 2)
  - [x] Extend the Reader transient session storage so the selected token survives refresh or route re-entry within the same browser session.
  - [x] Keep that state explicitly session-scoped and separate from any durable Library persistence.
  - [x] Avoid introducing a backend durable save path or database writes for unsaved session continuity.
- [x] Keep the Reader interaction model aligned with upcoming flashcard work (AC: 1, 2)
  - [x] Shape the panel and action area so Story `4.1` can later connect the real create/disabled-state behavior without redoing the layout from scratch.
  - [x] Avoid duplicating flashcard logic early; this story should create the UI contract and transient state only.
- [x] Verify the detail-panel pass end to end (AC: 1, 2)
  - [x] Run the backend and frontend verification commands after implementation.
  - [x] Add focused frontend coverage where practical for transient selected-token continuity.

## Dev Notes

- Story `2.3` already delivered inline prose rendering and token selection. Story `2.4` should deepen that interaction by turning the side panel into a proper vocabulary-inspection surface.
- The PRD and UX docs expect a future flashcard action area here, but actual flashcard persistence belongs to Epic `4`. This story should prepare the layout and state boundaries without faking completed flashcard functionality.
- Unsaved Reader continuity must remain transient. Do not write these sessions into durable backend storage yet.

### Relevant Current State

- `frontend/src/features/reader/components/reader-session-view.tsx` now supports token selection and a lightweight side-panel summary, but it does not yet persist the selected token through refreshes or route re-entry.
- `frontend/src/features/reader/lib/session-storage.ts` already persists the analyzed Reader session in `sessionStorage`, making it the right place to extend active-session continuity without creating durable backend persistence.
- `frontend/src/features/reader/components/reader-inline-prose.tsx` already drives token selection from inline prose and should remain the source of token interaction events.
- `frontend/src/components/reader/reader-shell.tsx` and `frontend/src/app/globals.css` already provide the two-column desktop layout and mobile stacking baseline for the detail panel.
- No flashcard create endpoint exists yet, so the action area in this story must remain UI-only or clearly disabled until Epic `4`.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Preserve the current Reader session-storage model and keep transient state inside the active browser session.
- Do not introduce durable persistence or backend writes for unsaved Reader continuity.
- Keep future flashcard integration points explicit, but do not invent mock backend behavior for them.

### Architecture Compliance

- Reader detail and continuity logic belongs inside the Reader feature boundary, not global app state.
- Session continuity for unsaved analysis should remain transient and local to the current session until Epic `3` introduces durable save flows.
- Do not add unrelated library or flashcard persistence concerns to satisfy this story.

### Library / Framework Requirements

- Reuse the existing App Router Reader pages, `ReaderShell`, and feature-local state patterns.
- Prefer `sessionStorage`-backed continuity within the existing Reader session helpers over introducing a global client store.
- Keep the flashcard action area structurally real and accessible even if it is disabled or informational for now.

### File Structure Requirements

- Primary frontend update targets:
  - `frontend/src/features/reader/components/reader-session-view.tsx`
  - `frontend/src/features/reader/components/reader-inline-prose.tsx`
  - `frontend/src/features/reader/lib/session-storage.ts`
  - `frontend/src/app/globals.css`
  - additional Reader feature components if needed
- Backend targets only if a very small contract tweak becomes necessary, which is not currently expected.

### Testing Requirements

- Frontend behavior matters most here because the story is about interaction continuity and panel presentation.
- At minimum, the implementation should cover:
  - selected-token detail panel content
  - selected-token continuity within the active browser session
  - stable missing-session fallback behavior
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story should stay frontend-focused and Reader-scoped.
- It should not expand into durable saves, folders, flashcard creation, or review scheduling.

### Git Intelligence Summary

- Recent commit pattern:
  - `66ce29d feat: implement story 2.3 interactive reader surface`
  - `1c188b6 docs: add story 2.3 context`
  - `3cd6145 feat: implement story 2.2 lexical reader analysis`
- Actionable takeaway:
  - Story `2.4` should build directly on the current inline Reader surface and selected-token state instead of revisiting layout or parser questions already solved in `2.2` and `2.3`.

### Latest Tech Information

- The current Reader UI already has reliable token positions and lexical detail, so the remaining work is continuity and panel depth rather than API or parsing changes.
- The current frontend build and lint loop is healthy, making this a good point to stay mostly inside the Reader feature without touching broader app infrastructure.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the completed Reader stories through `2.3`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD reader detail and flashcard-entry expectations: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture reader boundaries and transient-state guidance: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX token-detail expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current Reader baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-inline-prose.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/lib/session-storage.ts
  - /Users/dane/dev/kotobuddy/frontend/src/components/reader/reader-shell.tsx

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Upgraded the Reader side panel into a structured token-detail workbench with labeled lexical fields, learner-friendly definition copy, and a real flashcard action area that is visually present but explicitly deferred until Epic `4`.
- Extended the Reader transient-session storage to remember the selected token for the active browser session, so the current vocabulary inspection state survives refreshes and route re-entry without becoming durable library data.
- Kept the interaction boundary clean: no backend persistence was added, no flashcard records are faked, and the Reader detail state remains session-scoped inside the existing feature-local storage model.
- Preserved the calm desktop-first panel layout while keeping the details grid stackable for mobile-width layouts.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/2-4-token-detail-panel-and-transient-session-continuity.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- frontend/src/app/globals.css
- frontend/src/features/reader/components/reader-session-view.tsx
- frontend/src/features/reader/lib/session-storage.ts
