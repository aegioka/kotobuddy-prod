---
baseline_commit: aa263dc
---

# Story 1.7: Account settings, self-service access management, and automatic trial provisioning

Status: review

## Story

As an authenticated account holder,
I want my account to come online with trial access and a real settings surface,
so that I can immediately use Kotobuddy and manage password or billing details without founder intervention.

## Acceptance Criteria

1. Given I create a new local account or complete first-time Google sign-in, when account creation succeeds, then the backend automatically provisions the seven-day trial subscription record, and the new account becomes entitled without requiring a second manual trial-start action.
2. Given I open account settings while authenticated, when the page loads successfully, then I see my profile identity, authentication method, and current access state, and I can reach the correct self-service actions for password recovery and billing management from that surface instead of a placeholder page.
3. Given my account uses Google-only authentication, when I open account settings, then the UI explains that password login is not enabled for that account, and it avoids showing dead-end password controls while still exposing billing and account-context actions.
4. Given billing or account data is temporarily unavailable, when the settings surface cannot load one part of the page, then it shows clear recovery messaging and retry-safe actions, and it never collapses into an empty shell or misleading blank state.

## Tasks / Subtasks

- [x] Automatically provision trial access for new accounts (AC: 1)
  - [x] Update local registration so successful first-time account creation also creates the initial subscription row in `trialing` state.
  - [x] Update first-time Google-account creation so the same automatic trial provisioning happens there too.
  - [x] Preserve idempotency so returning users, linked users, or already-entitled users do not get duplicate or reset trial windows.
- [x] Build a real authenticated account settings surface (AC: 2, 3, 4)
  - [x] Replace the current placeholder account settings page with a structured account-management view that shows profile identity, auth method, and current access state.
  - [x] Expose correct self-service paths for local-password recovery/update and for Stripe-backed billing management.
  - [x] Show different guidance for Google-only accounts versus local-password-capable accounts.
- [x] Reuse and integrate the existing billing/settings foundations cleanly (AC: 2, 4)
  - [x] Reuse the existing billing status and Stripe portal actions rather than creating a second disconnected billing implementation.
  - [x] Decide whether billing actions are embedded directly into the account settings surface or presented as a clear settings hub that routes into the existing billing settings page, but avoid dead-end placeholders either way.
  - [x] Keep error states specific and actionable so a partial data-load problem does not degrade into a blank page.
- [x] Add backend and frontend verification coverage (AC: 1, 2, 3, 4)
  - [x] Add backend tests proving new local and first-time Google accounts receive trial records automatically.
  - [x] Add frontend or integration-level coverage for the account settings surface states, especially Google-only auth and unavailable billing/account data states.
  - [x] Run the standard verification commands after implementation.

## Dev Notes

- Recent live validation exposed two real product gaps that this story should close:
  - new Google-created accounts can exist without a `subscriptions` row, which leaves them unable to access entitled product flows even though signup succeeded
  - `frontend/src/app/(app)/settings/account/page.tsx` is still a stub that renders only a title and one sentence
- This story should not introduce an owner/admin bypass, a fake entitlement shortcut, or a second source of billing truth. It should make the existing public production flow behave correctly.
- The production stack is already live on `kotobuddy.com`, `api.kotobuddy.com`, Google OAuth, Stripe, and Neon. Implementation should respect those real integrations and avoid reintroducing localhost assumptions.

### Relevant Current State

- `backend/src/kotobuddy_api/api/v1/auth.py` currently handles local registration, login, Google start/callback, logout, forgot-password, and reset-password flows.
- `backend/src/kotobuddy_api/services/billing/entitlements.py` already contains the trial-start and entitlement snapshot logic, including `start_trial(...)`.
- `frontend/src/app/(app)/settings/account/page.tsx` is still a placeholder shell.
- `frontend/src/app/(app)/settings/billing/page.tsx` and `frontend/src/features/billing/components/billing-settings-panel.tsx` already provide real billing-status, checkout, and Stripe portal behavior.
- `frontend/src/app/(app)/layout.tsx` already routes Settings navigation to `/settings/account`, so the account page is the user-facing settings entry point right now.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Preserve the normalized API error model and backend-owned session behavior already established in Epic 1.
- Keep automatic trial creation idempotent and scoped to first-time account creation only.
- Do not hardcode or expose any Stripe, Google, Neon, or session secrets in frontend code.

### Architecture Compliance

- Auth routes remain thin; account creation and automatic trial provisioning belong in auth and billing service boundaries, not in presentation code.
- Billing state remains backed by the local subscription model and Stripe reconciliation, not by frontend-only assumptions.
- The account settings surface should compose existing domain features rather than duplicating billing or password-reset logic in a new parallel implementation.
- Continue honoring production-safe cookie and domain behavior across `www.kotobuddy.com` and `api.kotobuddy.com`.

### Library / Framework Requirements

- Reuse the current billing query/mutation hooks and Stripe portal launch behavior where possible.
- Reuse the existing forgot-password and reset-password flows for local accounts instead of inventing a second password-management backend path.
- Keep Google-only account messaging explicit and calm rather than surfacing broken password actions.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/auth.py`
  - `backend/src/kotobuddy_api/services/auth/`
  - `backend/src/kotobuddy_api/services/billing/entitlements.py`
  - `backend/src/kotobuddy_api/repositories/subscriptions.py`
  - `backend/src/kotobuddy_api/tests/unit/test_auth.py`
- Primary frontend update targets:
  - `frontend/src/app/(app)/settings/account/page.tsx`
  - `frontend/src/features/auth/`
  - `frontend/src/features/billing/`
  - `frontend/src/lib/constants/routes.ts`
- Secondary targets only if needed:
  - `frontend/src/app/globals.css`
  - `frontend/src/components/`

### Testing Requirements

- Backend coverage matters for the automatic trial-provisioning regression and must prove:
  - local register creates exactly one entitled trial subscription
  - first-time Google signup creates exactly one entitled trial subscription
  - returning or already-linked Google users do not receive duplicate trial records
- Frontend coverage or strong manual verification should prove:
  - account settings is no longer a placeholder
  - local-password-capable users can reach password-management actions
  - Google-only users see the right guidance
  - billing/account partial failures surface actionable recovery messaging
- Recommended verification commands after implementation:
  - `./backend/.venv/bin/pytest`
  - `./backend/.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This is a cross-stack Epic 1 follow-on story. It should stay within auth, billing, and settings-account surfaces.
- It should not expand into Reader, Library, Flashcards, Review, or Language Engine behavior.

### Git Intelligence Summary

- Recent commit pattern:
  - `95b699e fix: harden production auth redirects`
  - `aa263dc fix: share auth cookies across app domains`
  - `3f964d9 fix: accept comma-separated cors origins`
- Actionable takeaway:
  - this story should build on the production-hardening work already completed and close the remaining onboarding/settings gaps rather than reopening auth architecture decisions.

### Latest Tech Information

- The Stripe billing flow and customer portal are already live and should be reused rather than reimplemented.
- The settings entry route is live in production, so a placeholder page now creates a real user-facing dead end.
- Trial access is currently modeled through the local `subscriptions` table and should be provisioned at account-creation time for first-time users.

### Project Context Reference

- No additional constraints were found beyond the PRD, architecture, UX docs, completed Epic 1 work, and the production validation findings captured in this story.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD auth and billing scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture auth, billing, and settings boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX settings and billing tone expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend implementation:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/auth/oauth_google.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/entitlements.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/subscriptions.py
- Current frontend implementation:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/settings/account/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/settings/billing/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/billing/components/billing-settings-panel.tsx

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `./backend/.venv/bin/pytest`
- `PYTHONPATH=backend/src ./backend/.venv/bin/pytest`
- `./backend/.venv/bin/python -m compileall backend/src/kotobuddy_api`
- `npm --prefix frontend run lint`
- `npm --prefix frontend run build`
- `git diff -- backend/src/kotobuddy_api/api/v1/auth.py backend/src/kotobuddy_api/services/auth/oauth_google.py backend/src/kotobuddy_api/tests/unit/test_auth.py`

### Completion Notes List

- Automatic trial provisioning is now part of both local registration and first-time Google account creation, while keeping returning or linked users from receiving duplicate trial windows.
- Added `/api/v1/me/settings` so the authenticated app can render account identity and auth-method context without overloading the login/register response contract.
- Replaced the placeholder account settings page with a real settings surface that supports local password-reset email requests, Google-only guidance, access-state visibility, and direct routes into Stripe-backed billing management.
- Updated the test suite to treat signup as immediately entitled, which closed the product gap and aligned Reader, Library, Flashcards, and Review helpers with the new onboarding contract.
- Added `pytest.ini` so the project’s standard backend test command works from repo root without requiring a manual `PYTHONPATH` override.
- Pre-implementation audit found two real issues: the placeholder account settings page and the partially applied auto-trial change that broke entitlement assumptions across the codebase. Post-implementation audit found no remaining blockers in billing, subscription, account creation/management, or reader/language-engine behavior.

### File List

- _bmad-output/implementation-artifacts/1-7-account-settings-self-service-and-automatic-trial-provisioning.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/src/kotobuddy_api/api/v1/auth.py
- backend/src/kotobuddy_api/api/v1/me.py
- backend/src/kotobuddy_api/repositories/oauth_accounts.py
- backend/src/kotobuddy_api/schemas/auth.py
- backend/src/kotobuddy_api/services/auth/oauth_google.py
- backend/src/kotobuddy_api/tests/unit/test_auth.py
- backend/src/kotobuddy_api/tests/unit/test_billing.py
- backend/src/kotobuddy_api/tests/unit/test_billing_stripe.py
- backend/src/kotobuddy_api/tests/unit/test_cards.py
- backend/src/kotobuddy_api/tests/unit/test_folders.py
- backend/src/kotobuddy_api/tests/unit/test_reader.py
- backend/src/kotobuddy_api/tests/unit/test_reviews.py
- backend/src/kotobuddy_api/tests/unit/test_texts.py
- frontend/src/app/(app)/settings/account/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/account/api/account-client.ts
- frontend/src/features/account/components/account-settings-panel.tsx
- frontend/src/features/account/hooks/use-account-settings.ts
- frontend/src/features/account/types.ts
- frontend/src/lib/constants/routes.ts
- frontend/src/lib/query/query-keys.ts
- pytest.ini
