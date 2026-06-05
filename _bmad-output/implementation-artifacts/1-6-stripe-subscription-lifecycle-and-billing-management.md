---
baseline_commit: 2ca7467
---

# Story 1.6: Stripe subscription lifecycle and billing management

Status: review

## Story

As a trial user approaching paid usage,
I want to start, convert, and manage my subscription through Stripe,
so that I can continue using Kotobuddy without manual billing support.

## Acceptance Criteria

1. Given I need to start or continue paid access, when I trigger the billing flow, then the backend creates a Stripe Checkout session for the configured product and price, and the frontend routes me through the hosted checkout experience.
2. Given Stripe sends subscription lifecycle webhooks, when the backend receives them, then webhook signatures are verified, and local subscription state is updated idempotently for trialing, active, canceled, or expired access states.
3. Given I am an authenticated account holder, when I open billing settings, then I can launch a Stripe customer portal session, and the UI shows respectful billing-state messaging consistent with the UX spec.

## Tasks / Subtasks

- [x] Extend the billing data model for Stripe-managed lifecycle state (AC: 1, 2, 3)
  - [x] Expand the current local subscription model with the Stripe identity fields needed to reconcile customer, subscription, and price ownership over time.
  - [x] Add repository methods for idempotent create/update behavior when Stripe checkout or webhook events arrive.
  - [x] Record any schema changes as migration artifacts under `backend/migrations/versions/`.
- [x] Implement Stripe checkout and customer portal backend flows (AC: 1, 3)
  - [x] Replace the current Stripe checkout and customer portal placeholders with real integration-boundary logic that creates hosted sessions using configured env vars.
  - [x] Add authenticated `/api/v1/billing` endpoints for starting checkout and launching the customer portal.
  - [x] Keep vendor-specific mapping and SDK calls inside the Stripe integration and billing service boundaries.
- [x] Implement Stripe webhook verification and subscription reconciliation (AC: 2)
  - [x] Add a webhook endpoint that verifies Stripe signatures before processing events.
  - [x] Reconcile relevant checkout and subscription events into the local subscription record idempotently.
  - [x] Preserve access-state compatibility with the trial gating introduced in Story `1.5`.
- [x] Connect the billing UI to the hosted Stripe flows (AC: 1, 3)
  - [x] Update the billing settings experience so trialing, active, expired, or inactive users can launch the correct hosted Stripe action.
  - [x] Route inactive or expired users toward checkout rather than leaving them on a dead-end message.
  - [x] Preserve the calm, direct billing tone from the UX spec without adding manipulative urgency.
- [x] Add verification coverage for Stripe integration boundaries (AC: 1, 2, 3)
  - [x] Add backend tests for checkout creation, webhook verification/failure handling, idempotent reconciliation, and portal launch behavior.
  - [x] Run the available verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- Story `1.5` established local entitlement truth and the one-time trial activation path. Story `1.6` should layer Stripe lifecycle behavior on top of that existing subscription model rather than replacing it wholesale.
- Real owner-controlled Stripe credentials may not be connected in every environment yet. This story should define the real integration boundary and safe failure behavior without requiring a live production hookup during local implementation.
- This story should not expand into reader, library, flashcards, or review work. Stay inside billing, entitlement reconciliation, and billing-surface UX.

### Relevant Current State

- `backend/src/kotobuddy_api/services/billing/checkout.py`, `customer_portal.py`, and `webhooks.py` are still placeholders.
- `backend/src/kotobuddy_api/integrations/stripe/client.py`, `mappers.py`, and `signatures.py` are still placeholders.
- `backend/src/kotobuddy_api/api/v1/billing.py` now has real `status` and `trial/start` routes from Story `1.5`, but no checkout, portal, or webhook endpoints yet.
- `backend/src/kotobuddy_api/db/models/subscription.py` now exists and already stores local status, trial start, and current access window end time.
- `frontend/src/app/(app)/settings/billing/page.tsx` now shows entitlement-aware local billing state and can start the trial, but it does not yet launch any Stripe-hosted flows.
- Story `1.5` already tightened the frontend proxy around backend entitlement truth, so Stripe reconciliation must preserve that contract.

### Technical Requirements

- Stay within the selected stack and repo baseline:
  - Backend: `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `asyncpg`
  - Frontend: `Next.js App Router`, `React 19`, `TypeScript`
- Reuse the backend-owned entitlement model from Story `1.5`.
- Verify Stripe webhooks cryptographically before accepting them.
- Keep checkout, portal, and webhook behavior behind settings-backed configuration and service boundaries.
- Return normalized API errors shaped as:
  - `code`
  - `message`
  - optional `details`

### Architecture Compliance

- Stripe SDK and payload specifics belong inside the Stripe integration and billing service layer, not in generic route handlers or presentation components.
- Keep `/api/v1/billing` handlers thin. Checkout creation, portal creation, and webhook reconciliation belong in the billing service domain.
- Preserve idempotent local subscription updates when processing Stripe lifecycle events.
- Maintain the single local subscription truth model and let Stripe events update that record rather than introducing a parallel access store.

### Library / Framework Requirements

- Reuse the current billing status and entitlement logic from Story `1.5`.
- Reuse the existing billing settings surface and frontend query structure instead of inventing a disconnected checkout page unless the hosted Stripe redirect path genuinely requires it.
- Keep secret keys and webhook secrets in environment-backed settings only; do not hardcode them into frontend or backend code.

### File Structure Requirements

- Primary backend update targets:
  - `backend/src/kotobuddy_api/api/v1/billing.py`
  - `backend/src/kotobuddy_api/schemas/billing.py`
  - `backend/src/kotobuddy_api/repositories/subscriptions.py`
  - `backend/src/kotobuddy_api/services/billing/checkout.py`
  - `backend/src/kotobuddy_api/services/billing/customer_portal.py`
  - `backend/src/kotobuddy_api/services/billing/webhooks.py`
  - `backend/src/kotobuddy_api/integrations/stripe/`
  - `backend/migrations/versions/`
- Primary frontend update targets:
  - `frontend/src/app/(app)/settings/billing/page.tsx`
  - `frontend/src/features/billing/`
- Secondary targets only if needed:
  - `frontend/src/lib/query/`
  - `frontend/src/lib/constants/routes.ts`
  - `frontend/src/app/globals.css`

### Testing Requirements

- Backend coverage matters most here because billing correctness and webhook safety are high-stakes.
- At minimum, the implementation should cover:
  - checkout session creation for an authenticated user
  - portal session creation for an authenticated user
  - rejected webhook signatures
  - idempotent Stripe event reconciliation into the local subscription state
- Recommended verification commands after implementation:
  - `./.venv/bin/pytest`
  - `./.venv/bin/python -m compileall src/kotobuddy_api`
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build`

### Project Structure Notes

- This story is cross-stack but should stay contained inside billing, entitlement reconciliation, and billing-surface UX.
- It should not require reader, library, flashcard, review, or language-engine changes.

### Git Intelligence Summary

- Recent commit pattern:
  - `2ca7467 feat: implement story 1.5 trial gating and entitlements`
  - `5bc7b33 docs: add story 1.5 context`
  - `efe257f feat: implement story 1.4 google oauth sign-in`
- Actionable takeaway:
  - Story `1.6` should treat Story `1.5`’s local subscription model as the canonical access layer and use Stripe only to drive updates into that truth model.

### Latest Tech Information

- The billing settings page is now a real authenticated recovery surface, so Stripe-hosted actions should plug into it directly instead of spawning an unrelated billing UI.
- The repo currently has no real Stripe SDK dependency installed yet, so this story can add it explicitly and test through mocked integration boundaries.

### Project Context Reference

- No additional project-context constraints were found beyond the PRD, architecture, UX docs, completed Epic 1 stories, and the current local billing baseline.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD billing scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture billing and integration boundaries: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX billing messaging expectations:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current backend scaffold:
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/api/v1/billing.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/db/models/subscription.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/repositories/subscriptions.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/checkout.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/customer_portal.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/services/billing/webhooks.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/integrations/stripe/client.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/integrations/stripe/mappers.py
  - /Users/dane/dev/kotobuddy/backend/src/kotobuddy_api/integrations/stripe/signatures.py
- Current frontend scaffold:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(app)/settings/billing/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/features/billing/

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git status --short`
- `git rev-parse --short HEAD`

### Completion Notes List

- Added the official `stripe` Python SDK to the backend environment and extended the local subscription model with Stripe customer, subscription, and price identifiers plus an idempotent `stripe_events` log.
- Implemented real `/api/v1/billing/checkout`, `/portal`, and `/webhooks/stripe` routes with provider-specific behavior isolated inside the Stripe integration and billing service boundaries.
- Added checkout, portal, signature-verification, and webhook-reconciliation code paths that update the local subscription truth model established in Story `1.5`.
- Upgraded billing status responses and the billing settings UI so users can start a trial, open hosted checkout, or launch the Stripe portal based on their current entitlement and Stripe-customer state.
- Added backend coverage for checkout, portal, invalid webhook signatures, and idempotent Stripe reconciliation, while preserving the existing trial/entitlement tests from Story `1.5`.
- Verification passed with `./.venv/bin/pytest`, `./.venv/bin/python -m compileall src/kotobuddy_api`, `npm --prefix frontend run lint`, and `npm --prefix frontend run build`.

### File List

- _bmad-output/implementation-artifacts/1-6-stripe-subscription-lifecycle-and-billing-management.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
- .env.example
- backend/.env.example
- backend/migrations/versions/20260605_2045_add_stripe_subscription_fields.py
- backend/pyproject.toml
- backend/src/kotobuddy_api/api/v1/billing.py
- backend/src/kotobuddy_api/config/settings.py
- backend/src/kotobuddy_api/db/models/__init__.py
- backend/src/kotobuddy_api/db/models/stripe_event.py
- backend/src/kotobuddy_api/db/models/subscription.py
- backend/src/kotobuddy_api/integrations/stripe/client.py
- backend/src/kotobuddy_api/integrations/stripe/mappers.py
- backend/src/kotobuddy_api/integrations/stripe/signatures.py
- backend/src/kotobuddy_api/repositories/stripe_events.py
- backend/src/kotobuddy_api/repositories/subscriptions.py
- backend/src/kotobuddy_api/schemas/billing.py
- backend/src/kotobuddy_api/services/billing/checkout.py
- backend/src/kotobuddy_api/services/billing/customer_portal.py
- backend/src/kotobuddy_api/services/billing/entitlements.py
- backend/src/kotobuddy_api/services/billing/webhooks.py
- backend/src/kotobuddy_api/tests/unit/test_billing.py
- backend/src/kotobuddy_api/tests/unit/test_billing_stripe.py
- backend/uv.lock
- frontend/src/app/(app)/settings/billing/page.tsx
- frontend/src/features/billing/api/billing-client.ts
- frontend/src/features/billing/components/billing-settings-panel.tsx
- frontend/src/features/billing/hooks/use-billing-status.ts
- frontend/src/features/billing/types.ts
