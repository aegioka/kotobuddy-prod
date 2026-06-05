---
baseline_commit: d72151d
---

# Story 1.4: Google OAuth sign-in with unified account sessions

Status: review

## Story

As a user who prefers Google login,
I want to authenticate with Google,
so that I can access Kotobuddy without creating a separate password flow.

## Acceptance Criteria

1. Given I choose Google sign-in from the auth surface, when the OAuth flow succeeds, then the backend links or creates a unified account record and it issues the same backend-owned session model used by local login.
2. Given OAuth credentials or callback handling are misconfigured, when sign-in cannot complete, then the user receives a clear retry-safe error state and the implementation keeps provider-specific logic inside the integration boundary.

## Tasks / Subtasks

- [x] Add unified account persistence for Google identities (AC: 1, 2)
  - [x] Extend the backend auth data model with an OAuth-account record linked to the existing `users` table instead of creating a separate user system.
  - [x] Add repository methods for resolving a user by Google provider identity and linking a Google identity to an existing or newly created Kotobuddy account.
  - [x] Record the schema change as a migration artifact under `backend/migrations/versions/`.
- [x] Implement Google OAuth provider integration and backend flow (AC: 1, 2)
  - [x] Replace the current placeholders in `backend/src/kotobuddy_api/services/auth/oauth_google.py` and `backend/src/kotobuddy_api/integrations/oauth/google.py` with a real provider-boundary design for Google OAuth start, callback exchange, and profile extraction.
  - [x] Add auth endpoints in `backend/src/kotobuddy_api/api/v1/auth.py` for starting the Google flow and handling the callback result.
  - [x] Reuse the same backend-owned session issuance path from local auth so Google sign-in ends with the same HttpOnly cookie model.
- [x] Preserve unified account semantics and safe failure behavior (AC: 1, 2)
  - [x] Ensure a Google-authenticated user ends up in the same `users` model used by local accounts, with Google-only accounts still compatible with the current password-reset safety rules.
  - [x] Keep Google-specific logic inside the integration and auth-service boundaries rather than leaking it into generic route or session code.
  - [x] Return clear retry-safe errors for misconfiguration, callback failure, or provider rejection without exposing sensitive secrets or provider internals.
- [x] Connect the frontend auth surface to Google sign-in (AC: 1, 2)
  - [x] Add Google sign-in entry points to the current login and register surfaces without replacing the existing local-account forms.
  - [x] Add feature-scoped frontend auth client helpers for starting or completing the Google flow, keeping provider specifics out of page components.
  - [x] Preserve the calm, non-gimmicky auth UX and show a clear error state if Google sign-in cannot complete.
- [x] Add verification coverage for the OAuth slice (AC: 1, 2)
  - [x] Add backend tests for user creation/linking behavior, unified session issuance, and misconfiguration or callback failure handling.
  - [x] Run the available backend and frontend verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story is only for Google OAuth sign-in. Do not mix it with entitlement checks, Stripe trial activation, or reader-domain behavior.
- The architecture already chose a unified account model where one user can connect local credentials and Google OAuth identities. This story should implement that directly rather than introducing a parallel “Google user” concept.
- Story `1.2` already established local account auth and session issuance; Story `1.3` extended auth with password recovery. Story `1.4` must reuse that same session model and account base rather than bypassing them.
- Live Google credentials may not be configured yet in every environment. The implementation should still define the real integration boundary and safe failure behavior even when credentials are absent or callback URLs are not fully wired.

### Relevant Current State

- `backend/src/kotobuddy_api/services/auth/oauth_google.py` is still a placeholder.
- `backend/src/kotobuddy_api/integrations/oauth/google.py` is also still a placeholder, so this story needs to define the actual provider integration boundary.
- `backend/src/kotobuddy_api/api/v1/auth.py` currently handles local register/login/logout and password recovery, but has no OAuth routes yet.
- `backend/src/kotobuddy_api/db/models/user.py` already supports nullable `password_hash`, which is important because Google-only accounts should not be forced to have a local password.
- The repo currently has no `oauth_account` model or repository implementation, even though the architecture reserved a place for it.
- `frontend/src/app/(auth)/login/page.tsx` and `frontend/src/app/(auth)/register/page.tsx` already host real local-auth forms and are the correct place to add Google sign-in entry points without replacing the current path.
- `frontend/src/features/auth/api/` and `frontend/src/features/auth/components/` now exist and should be extended rather than bypassed.

### Technical Requirements

- Stay within the selected stack and current repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reuse the backend-owned session cookie model already implemented for local accounts.
- Respect the configured Google env vars already present in settings:
  - `KOTOBUDDY_GOOGLE_CLIENT_ID`
  - `KOTOBUDDY_GOOGLE_CLIENT_SECRET`
- OAuth callback handling should be robust to missing configuration and invalid state or provider responses.
- Unified-account behavior should not break existing local auth or password reset flows.

### Architecture Compliance

- Provider-specific Google logic belongs inside the OAuth integration boundary and auth service layer, not in generic route handlers or session code.
- Keep route handlers thin. OAuth orchestration belongs in `services/auth/oauth_google.py`.
- Preserve the normalized API error shape:
  - `code`
  - `message`
  - optional `details`
- Maintain the single `users` system with linked identities rather than duplicating user domains by auth method.

### Library / Framework Requirements

- Reuse the existing session issuance path from `services/auth/sessions.py` for Google-authenticated sessions.
- Reuse the frontend auth feature structure and `AuthShell` patterns instead of inventing a separate OAuth-only page shell unless a callback page is genuinely needed.
- Keep provider credentials and callback logic behind settings and the integration boundary; do not hardcode secrets or callback URLs in UI components.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/auth.py`
  - `backend/src/kotobuddy_api/services/auth/oauth_google.py`
  - `backend/src/kotobuddy_api/integrations/oauth/google.py`
  - `backend/src/kotobuddy_api/schemas/auth.py`
  - new OAuth account model/repository files if needed
  - `backend/migrations/versions/`
- Primary frontend update targets:
  - `frontend/src/app/(auth)/login/page.tsx`
  - `frontend/src/app/(auth)/register/page.tsx`
  - `frontend/src/features/auth/api/`
  - `frontend/src/features/auth/components/`
- Secondary targets only if needed:
  - `frontend/src/app/globals.css`
  - `frontend/src/lib/constants/routes.ts`
  - `frontend/src/proxy.ts`

### Testing Requirements

- Backend tests matter most here because account linking and callback safety are correctness-sensitive.
- At minimum, the implementation should cover:
  - Google sign-in creating a new unified account
  - Google sign-in linking to the correct account identity path
  - backend-owned session issuance after successful OAuth
  - safe failure behavior for missing credentials or callback/provider errors
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is cross-stack but should stay tightly contained inside the auth domain.
- It should not require changes to reader, library, flashcards, review, billing, or language-engine modules.

### Git Intelligence Summary

- Recent commit pattern:
  - `d72151d feat: implement story 1.3 password reset flow`
  - `2ec7ef8 docs: add story 1.3 context`
  - `47f6f83 chore: remove tracked vscode interpreter settings`
- Actionable takeaway:
  - Story `1.4` should extend the now-real auth subsystem instead of creating a separate auth lane. Google sign-in must converge on the same session and user model already established by Stories `1.2` and `1.3`.

### Latest Tech Information

- The auth App Router surfaces under `frontend/src/app/(auth)/...` remain the right user-facing entry points for Google sign-in.
- The architecture still expects real OAuth callback configuration to be handled as part of production integration work, so this story should prepare for live callback wiring without assuming every environment already has it.
- The backend verification loop using `.venv` and `pytest` is already working from the previous auth stories and should be reused.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the current auth baseline from Stories `1.2` and `1.3`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD access and auth scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture boundaries and unified-account auth model: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX auth-flow expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/oauth_google.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/integrations/oauth/google.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/user.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/login/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/register/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/auth/api/auth-client.ts
  - /Users/dane/dev/kotobuddy/frontend/src/features/auth/components/local-auth-form.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/auth/types.ts

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Added a unified `oauth_accounts` persistence layer and migration so Google identities link into the existing `users` table rather than creating a parallel user system.
- Implemented backend Google OAuth start/callback routes, signed state handling, provider-boundary token/profile exchange, and the same backend-owned session cookie flow used by local auth.
- Extended the login and register forms with Google entry points and retry-safe OAuth error messaging while keeping email/password auth intact.
- Explicitly declared `httpx` in the backend dependency set because the Google OAuth integration imports it directly.
- Installed the frontend workspace dependencies so VS Code can resolve the Next.js auth-surface imports again.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/1-4-google-oauth-sign-in-with-unified-account-sessions.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260605_1910_add_oauth_accounts.py
- backend/pyproject.toml
- backend/src/kotobuddy_api/api/v1/auth.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/oauth_account.py
- backend/src/kotobuddy_api/integrations/oauth/google.py
- backend/src/kotobuddy_api/repositories/oauth_accounts.py
- backend/src/kotobuddy_api/repositories/users.py
- backend/src/kotobuddy_api/services/auth/oauth_google.py
- backend/src/kotobuddy_api/tests/unit/test_auth.py
- backend/uv.lock
- frontend/src/app/(auth)/login/page.tsx
- frontend/src/app/(auth)/register/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/auth/api/auth-client.ts
- frontend/src/features/auth/components/local-auth-form.tsx
