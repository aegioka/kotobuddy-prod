---
baseline_commit: 4fa8898
---

# Story 1.2: Local account registration and secure session login

Status: review

## Story

As a new or returning user,
I want to register and log in with email and password,
so that I can access the product through a secure server-managed session.

## Acceptance Criteria

1. Given I submit valid registration details from the register flow, when the backend creates my account, then my password is stored as a secure hash and my account record is persisted with the fields needed for future session and billing flows.
2. Given I submit valid local login credentials, when authentication succeeds, then the backend creates a server-managed session record and the response sets a secure HttpOnly session cookie instead of exposing a client-managed token.
3. Given I submit invalid registration or login input, when the request fails validation or authentication, then the API returns the normalized error shape defined by the architecture and the frontend preserves user-friendly form feedback without leaking internals.

## Tasks / Subtasks

- [x] Implement backend registration and password-auth foundations (AC: 1, 3)
  - [x] Extend the current auth persistence layer in `backend/src/kotobuddy_api/repositories/users.py` and related models so local accounts can be created and queried by email without bypassing service boundaries.
  - [x] Add a maintained password-hashing path in `backend/src/kotobuddy_api/services/auth/password_auth.py` rather than writing custom crypto logic.
  - [x] Implement the register endpoint in `backend/src/kotobuddy_api/api/v1/auth.py` using typed schemas and normalized API errors for duplicate email or invalid input cases.
- [x] Implement server-managed login and logout sessions (AC: 2, 3)
  - [x] Extend `backend/src/kotobuddy_api/repositories/sessions.py` and `backend/src/kotobuddy_api/services/auth/sessions.py` to create, hash, persist, and invalidate session records.
  - [x] Update the login and logout endpoints in `backend/src/kotobuddy_api/api/v1/auth.py` so successful login sets the configured session cookie and logout clears it.
  - [x] Keep cookie issuance aligned with `backend/src/kotobuddy_api/config/security.py` and settings-backed names and secure flags.
- [x] Connect the frontend auth pages to the real local-account flow (AC: 1, 2, 3)
  - [x] Replace the placeholder auth pages in `frontend/src/app/(auth)/register/page.tsx` and `frontend/src/app/(auth)/login/page.tsx` with real form interactions that submit to the backend.
  - [x] Build the auth-specific API and type layer under `frontend/src/features/auth/` rather than placing request logic directly in page components.
  - [x] Preserve calm, readable form UX and surface normalized backend errors as user-friendly field or form feedback.
- [x] Make the initial gated-app handoff work with the new session cookie (AC: 2)
  - [x] Update `frontend/src/proxy.ts` so protected routes still stay gated for anonymous visitors but do not block a newly authenticated user solely because Story 1.1 used a blanket redirect.
  - [x] Preserve the distinction that actual entitlement logic remains for later stories; this story should only establish local-authenticated access behavior.
- [x] Add verification coverage for the auth/session slice (AC: 1, 2, 3)
  - [x] Add or extend backend tests for successful registration, successful login, invalid credentials, and duplicate-email rejection.
  - [x] Run the available backend and frontend verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story should establish the local email/password path only. Do not implement Google OAuth, password reset token delivery, or Stripe trial activation here.
- The architecture is explicit that sessions are backend-owned and delivered through secure HttpOnly cookies. Do not drift into JWT-in-localStorage or any frontend-managed token design.
- Story 1.1 already introduced a temporary proxy gate that redirects all protected routes to `/login`. Story 1.2 needs to evolve that gate just enough to let a logged-in user through when the session cookie exists, while leaving richer entitlement checks for Story 1.5.
- Preserve the current route-group structure: marketing, auth, and app shells stay separate.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/auth.py` currently exposes `/register`, `/login`, and `/logout`, but every route is still a `not_implemented` placeholder.
- `backend/src/kotobuddy_api/schemas/auth.py` already defines `RegisterRequest`, `LoginRequest`, and a minimal `AuthSessionResponse`, so the implementation should extend these instead of inventing a parallel contract.
- `backend/src/kotobuddy_api/db/models/user.py` already supports `email`, nullable `password_hash`, and `display_name`. That nullable hash is useful for later OAuth-linked accounts and should not be removed.
- `backend/src/kotobuddy_api/db/models/session.py` already has the shape needed for backend-managed sessions: `user_id`, `token_hash`, `expires_at`, and `created_at`.
- `backend/src/kotobuddy_api/api/errors/handlers.py` already defines the normalized error envelope and validation behavior. Auth failures should use this path rather than ad hoc `HTTPException(detail=...)` strings.
- `frontend/src/app/(auth)/register/page.tsx` and `frontend/src/app/(auth)/login/page.tsx` are still static `AuthShell` placeholders.
- `frontend/src/lib/api-client/http-client.ts` already sends `credentials: "include"`, which is the right baseline for cookie auth, but it currently throws plain text and will likely need to understand the normalized backend error shape.
- `frontend/src/proxy.ts` currently protects app routes by always redirecting to `/login`; it does not yet inspect the session cookie at all.
- The backend repo structure already reserves the right module boundaries for this story:
  - `services/auth/password_auth.py`
  - `services/auth/sessions.py`
  - `repositories/users.py`
  - `repositories/sessions.py`

### Technical Requirements

- Stay within the selected stack and current repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`, `TanStack Query`
- Use Python `3.12.x` compatibility. The repo is now pinned locally with `/Users/dane/dev/kotobuddy/.python-version` set to `3.12.7`, and `backend/pyproject.toml` already requires `>=3.12`.
- Do not store raw passwords anywhere in the database, logs, cookies, or client state.
- Session cookies must be HttpOnly and use the existing settings-backed cookie name from `KOTOBUDDY_SESSION_COOKIE_NAME`.
- Session persistence should store only a session token hash in the database, not a raw reusable session token.
- The first auth migration will likely be the first real Alembic revision in `backend/migrations/versions/`, which is currently empty.

### Architecture Compliance

- Backend-owned sessions are a hard architecture rule. Cookie issuance and validation belong to the backend auth/session layer, not to React components.
- Keep route handlers thin. Business logic belongs in auth services, with persistence logic in repositories.
- Preserve the normalized error shape:
  - `code`
  - `message`
  - optional `details`
- JSON at the frontend boundary should remain `camelCase`, even if Python internals stay `snake_case`.
- Do not collapse future auth modes together. This story is only local accounts; Google OAuth comes later and should remain separable.

### Library / Framework Requirements

- The current backend dependencies do not include a password-hashing library. Add a maintained option appropriate for FastAPI and Python 3.12, and avoid homemade hashing or reversible encryption.
- Reuse `backend/src/kotobuddy_api/config/security.py` for cookie configuration instead of duplicating cookie flags inline across handlers.
- Reuse `backend/src/kotobuddy_api/db/session.py` for async database access and `backend/src/kotobuddy_api/api/errors/handlers.py` for API error behavior.
- Reuse `frontend/src/lib/api-client/http-client.ts` and `frontend/src/lib/query/query-provider.tsx` if the implementation chooses TanStack Query for form mutations.
- Keep auth form state local or feature-scoped. Do not introduce a global client auth store unless the implementation proves it is necessary.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/auth.py`
  - `backend/src/kotobuddy_api/schemas/auth.py`
  - `backend/src/kotobuddy_api/repositories/users.py`
  - `backend/src/kotobuddy_api/repositories/sessions.py`
  - `backend/src/kotobuddy_api/services/auth/password_auth.py`
  - `backend/src/kotobuddy_api/services/auth/sessions.py`
  - `backend/src/kotobuddy_api/config/security.py`
  - `backend/migrations/versions/`
- Primary frontend update targets:
  - `frontend/src/app/(auth)/register/page.tsx`
  - `frontend/src/app/(auth)/login/page.tsx`
  - `frontend/src/features/auth/`
  - `frontend/src/lib/api-client/http-client.ts`
  - `frontend/src/proxy.ts`
- Secondary targets only if needed:
  - `backend/src/kotobuddy_api/api/dependencies/auth.py`
  - `backend/src/kotobuddy_api/api/v1/me.py`
  - `frontend/src/app/(app)/dashboard/page.tsx`

### Testing Requirements

- Backend tests matter more here than frontend snapshot coverage.
- At minimum, the implementation should add backend coverage for:
  - successful registration
  - duplicate email rejection
  - successful login
  - invalid credential rejection
  - logout clearing the session
- Recommended verification commands after implementation:
  - `uv run pytest`
  - `python3 -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`
- If a local browser run is feasible, verify register -> login -> protected page access manually.

### Project Structure Notes

- This story spans both apps, but it still fits the agreed boundaries cleanly:
  - frontend auth routes and feature modules
  - backend auth APIs, services, repositories, and persistence
- It should not touch reader, library, flashcards, billing, or language-engine modules except where shared auth/session boundaries require it.

### Git Intelligence Summary

- Recent commit pattern:
  - `4fa8898 feat: implement story 1.1 public marketing surfaces`
  - `b7bdc3a docs: add sprint tracker and story 1.1 context`
  - `6654ae5 chore: scaffold kotobuddy app foundation`
- Actionable takeaway:
  - The repo now has a clean public acquisition surface and a temporary protected-route proxy. Story 1.2 should extend those foundations instead of replacing them.

### Latest Tech Information

- The chosen App Router structure remains valid for auth pages; login and register should continue living under `frontend/src/app/(auth)/...`.
- FastAPI and the current project architecture both support cookie-based auth cleanly; there is no architectural reason to introduce token storage on the client.
- The current local Python requirement is aligned with the backend toolchain: Python 3.12 is supported by the pinned dependencies already in `backend/pyproject.toml`.

### Project Context Reference

- No additional project-context constraints were found beyond what is already represented in the PRD, architecture, UX docs, and current scaffold files.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD access and auth scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture boundaries and auth model: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX flow and auth surface expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/user.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/session.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/errors/handlers.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/config/security.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/config/settings.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/session.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/auth-shell.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/register/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/login/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/lib/api-client/http-client.ts
  - /Users/dane/dev/kotobuddy/frontend/src/lib/query/query-provider.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/proxy.ts

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`
- `./.venv/bin/pytest`
- `./.venv/bin/python -m compileall src/kotobuddy_api`
- `npm --prefix frontend run lint`
- `npm --prefix frontend run build`

### Completion Notes List

- Implemented local account registration, login, logout, and authenticated `/me` foundations using backend-owned session cookies, hashed passwords, and hashed persisted session tokens.
- Added the first schema migration for `users` and `sessions`, but did not assume a live Postgres hookup; the migration exists as tracked code until the database integration step applies it.
- Replaced placeholder login and register surfaces with real auth forms, feature-scoped client API code, normalized error handling, and a cookie-aware protected-route proxy handoff.
- Installed missing project dependencies so VS Code and local verification stop showing unresolved imports. Backend auth now uses `pwdlib[argon2]` and explicit `greenlet`; frontend packages were reinstalled.
- Added workspace-level VS Code Python settings so backend imports resolve against `backend/.venv` and `backend/src` by default.
- Verification completed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.
- Browser-based manual verification was not run in this story.

### File List

- .vscode/settings.json
- .env.example
- backend/migrations/versions/20260605_1818_create_auth_tables.py
- backend/pyproject.toml
- backend/src/kotobuddy_api/api/dependencies/auth.py
- backend/src/kotobuddy_api/api/v1/auth.py
- backend/src/kotobuddy_api/api/v1/me.py
- backend/src/kotobuddy_api/config/security.py
- backend/src/kotobuddy_api/config/settings.py
- backend/src/kotobuddy_api/repositories/sessions.py
- backend/src/kotobuddy_api/repositories/users.py
- backend/src/kotobuddy_api/schemas/auth.py
- backend/src/kotobuddy_api/services/auth/password_auth.py
- backend/src/kotobuddy_api/services/auth/sessions.py
- backend/src/kotobuddy_api/tests/unit/test_auth.py
- backend/uv.lock
- frontend/.env.example
- frontend/src/app/(auth)/auth-shell.tsx
- frontend/src/app/(auth)/login/page.tsx
- frontend/src/app/(auth)/register/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/auth/api/auth-client.ts
- frontend/src/features/auth/components/local-auth-form.tsx
- frontend/src/features/auth/types.ts
- frontend/src/lib/api-client/errors.ts
- frontend/src/lib/api-client/http-client.ts
- frontend/src/lib/config/env.ts
- frontend/src/lib/constants/routes.ts
- frontend/src/proxy.ts
- _bmad-output/implementation-artifacts/1-2-local-account-registration-and-secure-session-login.md
- _bmad-output/implementation-artifacts/sprint-status.yaml

### Change Log

- Added backend local auth, session issuance, cookie handling, and `/me` lookup foundations.
- Added the first auth migration and backend test coverage for register, login, invalid credentials, duplicate email rejection, and logout.
- Replaced placeholder auth pages with real forms and feature-scoped frontend auth client code.
- Updated environment samples and dependency locks to reflect the new auth/runtime requirements.
