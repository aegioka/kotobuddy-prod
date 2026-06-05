---
baseline_commit: efe257f
---

# Story 1.5: Trial activation, entitlement checks, and gated dashboard entry

Status: review

## Story

As a newly authenticated user,
I want my product access to reflect trial and entitlement status,
so that only active subscribers or trial users can use the study surfaces.

## Acceptance Criteria

1. Given I complete the initial trial-start path, when my entitlement becomes active, then I can reach the authenticated Dashboard and protected app routes, and backend entitlement checks allow access for trialing or active subscription states only.
2. Given I am unauthenticated or do not have an active entitlement, when I request protected routes or APIs, then the backend denies access, and the frontend routes me to login or the subscription-required recovery path instead of exposing study functionality.
3. Given the backend serves app functionality, when this story is completed, then protected access flows are mounted under `/api/v1`, and auth and entitlement concerns remain separated by the architecture’s domain boundaries.

## Tasks / Subtasks

- [x] Add durable subscription and entitlement persistence (AC: 1, 2, 3)
  - [x] Replace the current subscription placeholders with a real subscription record linked to the existing `users` model.
  - [x] Add repository methods for loading, creating, and updating the local subscription state needed for trialing, active, past-due, canceled, and expired access checks.
  - [x] Record the schema change as a migration artifact under `backend/migrations/versions/`.
- [x] Implement trial activation and entitlement evaluation in the backend (AC: 1, 2, 3)
  - [x] Add a backend-owned trial-start flow that activates the v1 seven-day trial for an authenticated user without depending on Stripe checkout yet.
  - [x] Replace the current `require_active_entitlement` placeholder with a real dependency or service-backed entitlement check layered on top of the existing auth requirement.
  - [x] Expose a billing or entitlement status endpoint under `/api/v1` that returns the current trial/subscription state for the signed-in user.
- [x] Apply entitlement gating across app entry surfaces (AC: 1, 2, 3)
  - [x] Update protected backend endpoints needed for app entry so authenticated-but-inactive users are denied with normalized API errors rather than raw framework errors.
  - [x] Replace the current frontend cookie-only proxy gate with a flow that respects actual backend entitlement state for Dashboard and protected app surfaces.
  - [x] Route inactive users toward a subscription-required or trial-start recovery path instead of dropping them into protected study screens.
- [x] Build the first post-login trial activation and gated dashboard UX (AC: 1, 2)
  - [x] Add the frontend action that lets an authenticated user start the seven-day trial once and proceed into the real app.
  - [x] Update Dashboard entry behavior so trialing or active users can proceed while inactive users see clear, respectful gating copy.
  - [x] Preserve the calm SaaS tone from the UX spec and avoid manipulative lock-screen behavior.
- [x] Add verification coverage for access-state correctness (AC: 1, 2, 3)
  - [x] Add backend tests for trial activation, active entitlement checks, inactive denial, and status-shape correctness.
  - [x] Add frontend or integration-level verification for the protected-route behavior and post-login recovery path where practical.
  - [x] Run the available verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story is about local entitlement truth and gated access, not full Stripe lifecycle work. Story `1.6` will add hosted checkout, webhooks, and customer portal flows.
- The current app already has real local auth, password reset, and Google OAuth. Story `1.5` should extend that authenticated base rather than reworking session behavior.
- The current frontend proxy only checks for the session cookie. That is intentionally too shallow for the PRD and should be replaced or complemented with real entitlement-aware behavior here.
- Since Stripe is not implemented yet, this story should create the local trial activation model and safe inactive-user recovery path without pretending checkout already exists.

### Relevant Current State

- `backend/src/kotobuddy_api/api/dependencies/auth.py` already provides `require_authenticated_user_id` based on the backend-owned session cookie.
- `backend/src/kotobuddy_api/api/dependencies/billing.py` is still a placeholder that raises a raw `HTTPException` saying entitlement checks are not implemented.
- `backend/src/kotobuddy_api/api/v1/billing.py` only exposes a placeholder `/status` route returning `{"status": "not_implemented"}`.
- `backend/src/kotobuddy_api/repositories/subscriptions.py` is still a stub with no persistence behavior.
- The backend currently has no subscription model or migration even though the architecture reserved space for it.
- `frontend/src/proxy.ts` currently protects app routes only by checking whether the session cookie exists, not whether the user has an active entitlement.
- `frontend/src/app/(app)/dashboard/page.tsx` exists as the authenticated home surface, and `frontend/src/app/(app)/settings/billing/page.tsx` exists as the future billing destination.
- Story `1.4` just completed unified auth, so this story can assume local accounts and Google OAuth both converge on the same signed-in user base.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reuse the existing backend-owned session cookie model and `require_authenticated_user_id` auth dependency.
- Return normalized API errors shaped as:
  - `code`
  - `message`
  - optional `details`
- Keep trial/subscription truth in backend-owned persistence rather than only in frontend state or cookies.
- Model a seven-day trial in a way that can later coexist cleanly with Stripe-managed subscription lifecycle updates in Story `1.6`.

### Architecture Compliance

- Entitlement logic belongs in billing-domain services and dependencies, not in generic route handlers or presentation components.
- Keep `/api/v1` route handlers thin. Trial activation and entitlement evaluation belong in the billing service layer.
- Preserve separation between auth concerns and billing concerns: auth proves who the user is; entitlement decides whether they may enter protected study surfaces.
- Maintain the single `users` domain with linked access state rather than creating a parallel “trial user” system.

### Library / Framework Requirements

- Reuse the existing auth dependency chain and session issuance model from Stories `1.2` through `1.4`.
- Reuse the frontend auth/app shell structure and existing route groups instead of inventing a separate gating shell unless genuinely needed.
- Prefer normalized FastAPI responses and backend checks over pushing entitlement logic into the Next.js proxy alone.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/dependencies/billing.py`
  - `backend/src/kotobuddy_api/api/v1/billing.py`
  - `backend/src/kotobuddy_api/schemas/billing.py`
  - `backend/src/kotobuddy_api/repositories/subscriptions.py`
  - new subscription model/service files if needed
  - `backend/migrations/versions/`
- Primary frontend update targets:
  - `frontend/src/proxy.ts`
  - `frontend/src/app/(app)/dashboard/`
  - `frontend/src/app/(app)/settings/billing/page.tsx`
  - `frontend/src/features/billing/`
- Secondary targets only if needed:
  - `frontend/src/lib/query/`
  - `frontend/src/lib/constants/routes.ts`
  - `frontend/src/app/globals.css`

### Testing Requirements

- Backend coverage matters most here because access control and entitlement truth are correctness-sensitive.
- At minimum, the implementation should cover:
  - authenticated user starting a trial
  - authenticated user with active entitlement gaining access
  - authenticated user without entitlement being denied safely
  - entitlement status serialization for the current user
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is cross-stack but should stay contained inside the auth and billing boundary plus the dashboard/app-entry surfaces.
- It should not yet require Stripe webhook processing, reader analysis, library persistence, flashcards, or review logic.

### Git Intelligence Summary

- Recent commit pattern:
  - `efe257f feat: implement story 1.4 google oauth sign-in`
  - `52f04ed docs: add story 1.4 context`
  - `d72151d feat: implement story 1.3 password reset flow`
- Actionable takeaway:
  - Story `1.5` should build directly on the now-real unified auth stack and turn “signed in” into “signed in and entitled,” without mixing in full Stripe lifecycle work yet.

### Latest Tech Information

- The current frontend app shell under `frontend/src/app/(app)/...` is already the right place to enforce gated entry after authentication.
- The marketing and auth surfaces are already separated from the app shell, so inactive-user recovery should preserve that shell distinction rather than blurring public and protected surfaces.
- The repo currently uses a root npm workspace plus the `frontend/` package, so dependency changes should continue to respect that structure.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, completed auth stories, and the current billing placeholders in the repo.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD access and billing scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture boundaries and billing/entitlement model: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX gated-access and dashboard expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/dependencies/auth.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/dependencies/billing.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/billing.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/subscriptions.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/proxy.ts
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/dashboard/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/settings/billing/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/billing/types.ts

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Added a durable local `subscriptions` model and migration, plus repository and billing-service logic for one-time seven-day trial activation and entitlement snapshots.
- Replaced the billing placeholders with real `/api/v1/billing/status` and `/api/v1/billing/trial/start` flows, and switched study-domain backend routes to use a real entitlement dependency instead of a stub.
- Updated the frontend proxy so cookie presence is no longer enough for study-route access; inactive signed-in users are redirected back to Dashboard with a recovery path instead.
- Reworked Dashboard and Billing settings into entitlement-aware entry surfaces that let signed-in inactive users start their trial without faking the Stripe lifecycle early.
- Backend verification surfaced a pre-existing auth bug around naive versus aware session-expiry datetimes under SQLite tests; that was fixed centrally in the session service and entitlement expiry handling.
- Frontend packages and backend Python dependencies are installed locally and imported successfully in the current dev environment. If VS Code still shows unresolved backend imports, the remaining issue is editor interpreter selection rather than missing packages in the repo environment.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/1-5-trial-activation-entitlement-checks-and-gated-dashboard-entry.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- backend/migrations/versions/20260605_2005_add_subscriptions.py
- backend/src/kotobuddy_api/api/dependencies/billing.py
- backend/src/kotobuddy_api/api/v1/billing.py
- backend/src/kotobuddy_api/api/v1/cards.py
- backend/src/kotobuddy_api/api/v1/folders.py
- backend/src/kotobuddy_api/api/v1/languages.py
- backend/src/kotobuddy_api/api/v1/reader.py
- backend/src/kotobuddy_api/api/v1/reviews.py
- backend/src/kotobuddy_api/api/v1/texts.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/subscription.py
- backend/src/kotobuddy_api/repositories/subscriptions.py
- backend/src/kotobuddy_api/schemas/billing.py
- backend/src/kotobuddy_api/services/auth/sessions.py
- backend/src/kotobuddy_api/services/billing/entitlements.py
- backend/src/kotobuddy_api/tests/unit/test_billing.py
- frontend/src/app/(app)/dashboard/page.tsx
- frontend/src/app/(app)/settings/billing/page.tsx
- frontend/src/app/globals.css
- frontend/src/features/billing/api/billing-client.ts
- frontend/src/features/billing/components/dashboard-access-panel.tsx
- frontend/src/features/billing/hooks/use-billing-status.ts
- frontend/src/features/billing/types.ts
- frontend/src/lib/constants/routes.ts
- frontend/src/proxy.ts
