---
baseline_commit: 2ef34bb
---

# Story 2.2: Language Engine tokenization and learner-friendly lexical output

Status: review

## Story

As a reader studying unfamiliar text,
I want token analysis to return useful lexical information,
so that I can understand what each selected word means without raw dictionary overload.

## Acceptance Criteria

1. Given the Reader submits Japanese text for analysis, when the Language Engine processes it, then the engine returns tokens with surface form, lemma, reading, part of speech, and learner-friendly definitions, and reader routes consume that output through the language-engine interface rather than directly invoking parser libraries.
2. Given the product's original prototype validated the parsing direction, when the initial implementation is wired, then it preserves or improves the learner-friendly characteristics of the prototype flow, and keeps parser- and dictionary-specific code isolated inside the Japanese engine implementation.

## Tasks / Subtasks

- [x] Replace the temporary token placeholder flow with real Japanese lexical analysis (AC: 1, 2)
  - [x] Add the parser and dictionary dependencies needed for the backend language engine and install them into the local backend environment.
  - [x] Update the Japanese engine implementation so tokenization, lemma extraction, readings, and part-of-speech values come from the parser stack rather than the current heuristic fallback.
  - [x] Keep parser-specific setup and normalization isolated inside `services/language_engine/japanese/`.
- [x] Add learner-friendly lexical enrichment to analyzed tokens (AC: 1, 2)
  - [x] Extend the Japanese engine so each token includes a learner-friendly definition where one can be resolved.
  - [x] Normalize or trim raw dictionary output enough to avoid dumping noisy source data directly into the Reader response.
  - [x] Preserve stable response compatibility with the Reader contract created in Story `2.1`.
- [x] Strengthen the backend Reader tests around lexical output (AC: 1, 2)
  - [x] Add or update tests to assert that successful analysis returns non-empty surface, lemma, reading, part-of-speech, and definition values for representative Japanese input.
  - [x] Keep entitlement and transport concerns tested through the Reader route without duplicating parser logic in route tests.
- [x] Verify the upgraded lexical output end to end (AC: 1, 2)
  - [x] Run the backend and frontend verification commands after implementation.
  - [x] Record any unavoidable local-environment or dictionary-data caveats in the story record.

## Dev Notes

- Story `2.1` already delivered the first real Reader round trip and transient session handoff. This story should deepen token quality without changing the overall Reader contract shape.
- The architecture explicitly reserves parser and dictionary logic for the `language_engine` boundary. Do not leak `fugashi`, `Jamdict`, or parser-normalization behavior into route handlers, schemas, or frontend code.
- The old prototype is relevant here as concept validation only. Preserve its learner-first analysis direction, but do not inherit terminal-app assumptions or unsafe shortcuts from it.

### Relevant Current State

- `backend/src/kotobuddy_api/services/language_engine/japanese/engine.py` now returns a real token list, but it still uses the temporary tokenizer fallback and placeholder lexical values such as `lemma=surface`, `reading=None`, `part_of_speech="unknown"`, and `definition=None`.
- `backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py` currently tokenizes by broad character-class runs only, which is enough for Story `2.1` but not the learner-facing lexical quality expected by the PRD.
- `backend/src/kotobuddy_api/services/reader/analysis.py` and `backend/src/kotobuddy_api/api/v1/reader.py` already provide the correct Reader orchestration boundary and should remain thin.
- `backend/src/kotobuddy_api/schemas/reader.py` now serializes Reader responses in the expected `camelCase` shape and should stay compatible with the frontend types.
- `backend/src/kotobuddy_api/tests/unit/test_reader.py` currently verifies entitlement, invalid input handling, and the presence of token output, but it does not yet assert meaningful lexical fields.
- `frontend/src/features/reader/` already consumes the Reader response and should not need architectural changes here unless a tiny presentation adjustment is required for richer token fields.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reuse the existing Reader API contract from Story `2.1` and preserve the `camelCase` API boundary.
- Keep dictionary and parser setup inside settings-backed or service-local code, not in route handlers or frontend components.
- Install any new backend dependencies into the actual local project environment and commit the manifest/lockfile updates if package changes are required.

### Architecture Compliance

- Reader routes continue to call only `services/reader/analysis.py`, which in turn calls the `LanguageEngineRegistry`.
- Parser-specific, dictionary-specific, and normalization-specific code belongs inside `services/language_engine/japanese/`.
- Do not add frontend-only fallback parsing or duplicate lexical transformation code outside the Japanese engine.
- Preserve the ability to improve token interactivity in Stories `2.3` and `2.4` without changing the fundamental Reader response shape again.

### Library / Framework Requirements

- Prefer the proven prototype-era parsing direction: `fugashi` with Japanese dictionary-backed enrichment, if still compatible with the current Python stack.
- Keep definitions learner-friendly rather than exposing raw source payloads or implementation-specific structures directly to the UI.
- If dictionary APIs require local assets or data initialization, document the local setup clearly and keep it confined to the backend language-engine layer.

### File Structure Requirements

- Primary backend update targets:
  - `backend/pyproject.toml`
  - `backend/uv.lock`
  - `backend/src/kotobuddy_api/services/language_engine/japanese/engine.py`
  - `backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py`
  - additional files under `backend/src/kotobuddy_api/services/language_engine/japanese/` if needed
  - `backend/src/kotobuddy_api/tests/unit/test_reader.py`
- Secondary targets only if needed:
  - `backend/src/kotobuddy_api/services/reader/analysis.py`
  - `frontend/src/features/reader/`

### Testing Requirements

- Backend coverage matters most here because lexical quality is the core product value.
- At minimum, the implementation should cover:
  - successful analysis returning stable lexical fields
  - Reader route compatibility after the engine upgrade
  - safe behavior when lexical enrichment data is unavailable for a token
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story should stay concentrated inside the Reader and language-engine backend boundaries.
- It should not expand into saved-text persistence, flashcards, review scheduling, or billing changes.

### Git Intelligence Summary

- Recent commit pattern:
  - `2ef34bb feat: implement story 2.1 reader session generation`
  - `54409f9 docs: add story 2.1 context`
  - `da448eb feat: implement story 1.6 stripe billing lifecycle`
- Actionable takeaway:
  - Story `2.2` should preserve the new Reader session flow from Story `2.1` and focus only on token quality and lexical usefulness.

### Latest Tech Information

- The current backend environment is already using Python `3.12.7` with a working `.venv` and `pytest` loop.
- Frontend dependencies are installed and the current Reader flow builds successfully, so this story can stay mostly backend-focused unless the richer token output reveals a small presentation gap.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, the prototype background, and the completed Story `2.1` Reader baseline.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD reader and lexical-analysis scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture reader and language-engine boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX reader expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Prototype background:
  - https://github.com/aegio22/kotobuddy
- Current backend baseline:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/reader/analysis.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/reader.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/reader.py
- Current frontend baseline:
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/api/reader-client.ts
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-analyze-form.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/reader/components/reader-session-view.tsx

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Added the real local lexical stack to the backend environment: `fugashi`, `ipadic`, `jamdict`, and `jamdict-data`, all installed into the project `.venv` and committed through `pyproject.toml` and `uv.lock`.
- Replaced the heuristic token splitter with a `fugashi`-backed tokenizer using `ipadic`, extracting surface, normalized lemma, reading, and part-of-speech values inside the Japanese language-engine boundary.
- Added local `Jamdict` lookup and learner-friendly definition formatting so Reader tokens now include concise definitions without depending on any external web service.
- Strengthened Reader route tests to assert real lexical output for representative Japanese input and updated the Reader session view to surface reading and definition data during the temporary token-list presentation.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.
- Local-environment caveat: `Jamdict` definitions required the packaged `jamdict-data` dependency in addition to the `jamdict` library itself; that is now installed and tracked in the backend dependency set.

### File List

- _bmad-output/implementation-artifacts/2-2-language-engine-tokenization-and-learner-friendly-lexical-output.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/pyproject.toml
- backend/src/kotobuddy_api/services/language_engine/japanese/definitions.py
- backend/src/kotobuddy_api/services/language_engine/japanese/dictionary.py
- backend/src/kotobuddy_api/services/language_engine/japanese/engine.py
- backend/src/kotobuddy_api/services/language_engine/japanese/normalization.py
- backend/src/kotobuddy_api/services/language_engine/japanese/tokenizer.py
- backend/src/kotobuddy_api/tests/unit/test_reader.py
- backend/uv.lock
- frontend/src/features/reader/components/reader-session-view.tsx
