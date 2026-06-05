---
baseline_commit: 47f6f83
---

# Story 1.3: Password reset for local accounts

Status: review

## Story

As a local-account user,
I want to recover my password without founder intervention,
so that I can regain access if I forget my credentials.

## Acceptance Criteria

1. Given I use the forgot-password flow with a valid local account email, when the backend accepts the request, then it creates a signed, time-limited, single-use reset token and the system is prepared to hand that token to the configured email-delivery integration.
2. Given I open a valid reset link and submit a new password, when the reset succeeds, then the password hash is replaced and the reset token is invalidated so it cannot be reused.
3. Given the account is Google-only or the token is invalid or expired, when I try to use password recovery, then the flow rejects the reset safely and the response does not reveal sensitive account-state details.

## Tasks / Subtasks

- [x] Add password-reset persistence and token lifecycle support (AC: 1, 2, 3)
  - [x] Extend the backend data model and first auth schema set with a reset-token record that supports single-use, expiry, and association to a local account.
  - [x] Add the required repository methods for creating, resolving, consuming, and invalidating reset tokens without leaking persistence logic into route handlers.
  - [x] Record this schema change as a migration artifact under `backend/migrations/versions/` rather than inventing tables ad hoc at runtime.
- [x] Implement backend forgot-password and reset-password services (AC: 1, 2, 3)
  - [x] Replace the placeholder `backend/src/kotobuddy_api/services/auth/password_reset.py` with real token issue and verification logic that uses signed, time-limited, single-use semantics.
  - [x] Add typed request and response schemas for the forgot-password and reset-password API surfaces in `backend/src/kotobuddy_api/schemas/auth.py`.
  - [x] Add API endpoints in `backend/src/kotobuddy_api/api/v1/auth.py` for requesting a reset and completing a reset using normalized error behavior.
- [x] Prepare the email-delivery integration boundary without assuming live provider provisioning yet (AC: 1, 3)
  - [x] Evolve `backend/src/kotobuddy_api/integrations/email/sender.py` from a placeholder into a provider boundary that can accept reset-email payloads.
  - [x] Keep the story compatible with the current project reality that a concrete live email provider may not be configured yet; the implementation should be prepared to hand off the token/link to the integration boundary rather than hardcode delivery logic into services.
  - [x] Preserve safe response behavior so forgot-password does not reveal whether an email belongs to a local, Google-only, or nonexistent account.
- [x] Connect the frontend forgot/reset pages to the backend flow (AC: 1, 2, 3)
  - [x] Replace the placeholder `frontend/src/app/(auth)/forgot-password/page.tsx` and `frontend/src/app/(auth)/reset-password/page.tsx` surfaces with real forms and calm success/error states.
  - [x] Add feature-scoped frontend auth client methods and types for requesting a reset and submitting a new password rather than placing request logic directly in page components.
  - [x] Preserve the existing reading-first auth tone and avoid sensitive account-state leaks in user-facing copy.
- [x] Add verification coverage for password reset behavior (AC: 1, 2, 3)
  - [x] Add backend tests for successful reset request preparation, successful password replacement, token invalidation after use, expired token rejection, and safe handling of unsupported account states.
  - [x] Run the available backend and frontend verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story is only for local-account password recovery. Do not mix it with Google OAuth sign-in, entitlement checks, or Stripe trial activation.
- The architecture already chose signed, time-limited, single-use reset tokens for local accounts. This story should implement that directly instead of inventing a different reset pattern.
- The project still does not have a live email provider wired to founder-owned credentials. That is okay here. The important outcome is that the backend produces the right reset artifact and passes it to the email integration boundary cleanly, with safe outward responses.
- Story `1.2` already established local auth, hashed passwords, backend-owned sessions, and the first auth migration. Story `1.3` should extend that baseline rather than reworking it.

### Relevant Current State

- `backend/src/kotobuddy_api/services/auth/password_reset.py` is still a one-line placeholder.
- `backend/src/kotobuddy_api/integrations/email/sender.py` is also still a placeholder, which means this story should establish the interface boundary for reset-email delivery.
- `backend/src/kotobuddy_api/api/v1/auth.py` currently implements `/register`, `/login`, and `/logout`, but no password recovery endpoints yet.
- `backend/src/kotobuddy_api/schemas/auth.py` currently contains only registration, login, and auth-session response models.
- `backend/src/kotobuddy_api/db/models/user.py` supports nullable `password_hash`, which matters here because Google-only users may exist later and should not be treated as local-reset eligible.
- The first auth migration already exists at `backend/migrations/versions/20260605_1818_create_auth_tables.py`. Password reset should extend the migration history cleanly instead of rewriting the original revision.
- `frontend/src/app/(auth)/forgot-password/page.tsx` and `frontend/src/app/(auth)/reset-password/page.tsx` are still static `AuthShell` placeholders.
- `frontend/src/features/auth/api/` and `frontend/src/features/auth/components/` now exist because Story `1.2` created the local auth client and form structure. Reuse that pattern instead of creating parallel auth abstractions.

### Technical Requirements

- Stay within the selected stack and current repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`, `pwdlib[argon2]`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Keep Python `3.12.x` compatibility and the current backend virtualenv workflow.
- Reset tokens must be signed, time-limited, and single-use. Do not store raw reusable reset secrets in a recoverable form.
- Password replacement must use the same maintained hashing approach introduced in Story `1.2`; do not fork password hashing behavior.
- Forgot-password responses should be intentionally non-revealing for unknown accounts, Google-only accounts, and unsupported states.

### Architecture Compliance

- Backend remains the source of truth for reset-token validation and password replacement.
- Keep route handlers thin. Reset business logic belongs in `services/auth/password_reset.py`, with repositories handling persistence details.
- Preserve the normalized API error shape:
  - `code`
  - `message`
  - optional `details`
- Keep email-provider specifics behind the integration boundary rather than embedding them in auth services or routes.
- Do not break the current separation between marketing, auth, and app route groups on the frontend.

### Library / Framework Requirements

- Reuse the existing `pwdlib[argon2]` hashing path from Story `1.2` for the final password replacement.
- Reuse `backend/src/kotobuddy_api/api/errors/handlers.py` for normalized API errors and `backend/src/kotobuddy_api/db/session.py` for DB access.
- Reuse the auth feature structure already introduced on the frontend:
  - `frontend/src/features/auth/api/`
  - `frontend/src/features/auth/components/`
  - `frontend/src/features/auth/types.ts`
- Reuse `AuthShell` and current auth-page styling patterns instead of inventing a separate visual treatment for recovery pages.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/auth.py`
  - `backend/src/kotobuddy_api/schemas/auth.py`
  - `backend/src/kotobuddy_api/services/auth/password_reset.py`
  - `backend/src/kotobuddy_api/integrations/email/sender.py`
  - `backend/src/kotobuddy_api/repositories/users.py`
  - new repository/model files if needed for reset-token persistence
  - `backend/migrations/versions/`
- Primary frontend update targets:
  - `frontend/src/app/(auth)/forgot-password/page.tsx`
  - `frontend/src/app/(auth)/reset-password/page.tsx`
  - `frontend/src/features/auth/api/`
  - `frontend/src/features/auth/components/`
  - `frontend/src/features/auth/types.ts`
- Secondary targets only if needed:
  - `frontend/src/app/globals.css`
  - `frontend/src/lib/api-client/http-client.ts`

### Testing Requirements

- Backend tests matter most here because token validity, expiry, and single-use semantics are security-sensitive.
- At minimum, the implementation should cover:
  - safe forgot-password acceptance for a valid local account
  - successful password replacement from a valid token
  - single-use invalidation after successful reset
  - invalid or expired token rejection
  - safe handling of unsupported account states without account enumeration leaks
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is still cross-stack, but narrower than Story `1.2`: it extends the existing auth foundation rather than introducing a brand-new domain.
- It should not require changes to reader, library, flashcards, review, billing, or language-engine modules.

### Git Intelligence Summary

- Recent commit pattern:
  - `47f6f83 chore: remove tracked vscode interpreter settings`
  - `69f6fe3 feat: implement story 1.2 local auth flow`
  - `1913c56 docs: add story 1.2 context`
- Actionable takeaway:
  - Story `1.2` is the immediate baseline. Password recovery should build on the current local-auth flow and frontend auth feature structure instead of rebuilding access flows from scratch.

### Latest Tech Information

- The App Router auth pages remain the correct location for forgot-password and reset-password screens under `frontend/src/app/(auth)/...`.
- The architecture still intentionally leaves concrete email-provider selection open, so this story should design for an integration boundary rather than assume a specific vendor account is live.
- The current backend environment and test harness are working with the `.venv` created by `uv`, and Story `1.2` already validated that verification flow.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, and the newly landed local-auth baseline from Story `1.2`.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD access and auth scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture boundaries and password-recovery model: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX auth-flow expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/schemas/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/password_reset.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/integrations/email/sender.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/user.py
  - /Users/dane/dev/kotobuddy/backend/migrations/versions/20260605_1818_create_auth_tables.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/forgot-password/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/reset-password/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(auth)/auth-shell.tsx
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
- `./.venv/bin/pytest`
- `./.venv/bin/python -m compileall src/kotobuddy_api`
- `npm --prefix frontend run lint`
- `npm --prefix frontend run build`

### Completion Notes List

- Added a dedicated password reset token model, migration, repository, and service layer with signed, time-limited, single-use token semantics tied to local accounts.
- Extended the auth API with safe forgot-password and reset-password endpoints that preserve non-enumerating forgot-password responses while allowing valid token redemption to replace the local password hash.
- Replaced the forgot-password and reset-password placeholders with real frontend forms, success states, and feature-scoped auth client methods that match the new backend flow.
- Prepared the email integration boundary with a typed reset-email payload and async send function without assuming a live provider account is already wired.
- Added backend coverage for happy-path reset, invalidation after use, expired token handling, and safe Google-only account behavior.
- Verification completed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.
- Browser-based manual verification was not run in this story.

### File List

- .env.example
- backend/.env.example
- backend/migrations/versions/20260605_1848_add_password_reset_tokens.py
- backend/src/kotobuddy_api/api/v1/auth.py
- backend/src/kotobuddy_api/config/settings.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/password_reset_token.py
- backend/src/kotobuddy_api/integrations/email/sender.py
- backend/src/kotobuddy_api/repositories/password_reset_tokens.py
- backend/src/kotobuddy_api/repositories/sessions.py
- backend/src/kotobuddy_api/repositories/users.py
- backend/src/kotobuddy_api/schemas/auth.py
- backend/src/kotobuddy_api/services/auth/password_reset.py
- backend/src/kotobuddy_api/tests/unit/test_auth.py
- frontend/src/app/(auth)/forgot-password/page.tsx
- frontend/src/app/(auth)/reset-password/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/auth/api/auth-client.ts
- frontend/src/features/auth/components/forgot-password-form.tsx
- frontend/src/features/auth/components/reset-password-form.tsx
- frontend/src/features/auth/types.ts
- frontend/src/lib/constants/routes.ts
- _bmad-output/implementation-artifacts/1-3-password-reset-for-local-accounts.md
- _bmad-output/implementation-artifacts/sprint-status.yaml

### Change Log

- Added backend password reset token persistence, migration history, reset services, and auth endpoints.
- Added a typed email integration boundary for password reset delivery preparation without assuming a live provider hookup.
- Replaced placeholder forgot/reset frontend pages with real recovery forms and auth client methods.
