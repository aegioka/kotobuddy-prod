---
baseline_commit: 6654ae5
---

# Story 1.1: Public marketing and trial-entry surfaces

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a prospective subscriber,
I want a polished public landing, pricing, and walkthrough flow,
so that I can understand Kotobuddy’s value and start a trial confidently.

## Acceptance Criteria

1. Given I visit the public site while unauthenticated, when I open the landing page, pricing page, or walkthrough page, then I see the calm reading-first visual direction, core value proposition, and clear routes to register, log in, and view pricing, and the actual study workflow is not usable without signup and trial start.
2. Given the current scaffold already contains marketing route groups and shared styling, when this story is implemented, then those scaffolded surfaces are extended rather than regenerated, and the implementation preserves the existing Next.js route structure and design-token direction from the UX documents.

## Tasks / Subtasks

- [x] Refine the shared marketing shell and public navigation (AC: 1, 2)
  - [x] Keep the existing `frontend/src/app/(marketing)/layout.tsx` route-group layout and evolve it rather than replacing the route structure.
  - [x] Improve `frontend/src/components/marketing/site-header.tsx` navigation and CTA behavior so public routes consistently route to pricing, demo, login, and register.
  - [x] Add or refine page-level metadata where appropriate for public marketing surfaces.
- [x] Expand the landing page into a clearer acquisition surface (AC: 1, 2)
  - [x] Extend `frontend/src/app/(marketing)/page.tsx` with stronger value communication, clearer proof/walkthrough framing, and clearer trial-entry CTA hierarchy.
  - [x] Preserve the existing reading-first visual language from the scaffold and UX docs instead of introducing a generic SaaS layout.
  - [x] Keep authenticated study surfaces inaccessible from marketing routes.
- [x] Replace placeholder pricing and demo pages with meaningful launch-ready content (AC: 1, 2)
  - [x] Upgrade `frontend/src/app/(marketing)/pricing/page.tsx` to explain the seven-day trial, the monthly subscription, and what the paywall protects.
  - [x] Upgrade `frontend/src/app/(marketing)/demo/page.tsx` into a lightweight walkthrough of paste -> analyze -> inspect -> save -> review.
  - [x] Ensure copy remains calm, literate, and non-manipulative.
- [x] Tighten responsive and accessibility behavior for public pages (AC: 1)
  - [x] Make sure marketing layouts remain usable on desktop-first and narrower mobile widths.
  - [x] Verify navigation, CTA links, and section structure are keyboard-usable and text-labeled.
  - [x] Preserve good semantic heading structure and readable content spacing.
- [x] Verify implementation safely against current scaffold constraints (AC: 2)
  - [x] Do not regenerate the frontend or move files out of the agreed `app/(marketing)` route group.
  - [x] Reuse existing shared components and CSS tokens before adding new primitives.
  - [x] Run the available verification commands after implementation and record any unavoidable gaps.

## Dev Notes

- This story is intentionally frontend-only. It should strengthen the public acquisition surface and preserve the gated-product boundary, but it should not attempt to implement auth, Stripe checkout, or backend entitlement logic yet.
- The current scaffold already satisfies the broad shape of the story: `app/(marketing)` exists, there is a shared marketing header, and the landing page already leans into the bookish visual direction. The implementation goal is to deepen and complete those surfaces, not restart them.
- Because Story 1.1 is the first executable story in Epic 1, it also establishes frontend content and style patterns that later auth and billing stories should follow.

### Relevant Current State

- `frontend/src/app/(marketing)/layout.tsx` already mounts `SiteHeader` for all marketing routes. Preserve this route-group layout pattern and extend it only as needed.
- `frontend/src/app/(marketing)/page.tsx` already has a strong hero and card-based proof section. The main change is to make the marketing flow feel more complete and more clearly connected to trial start.
- `frontend/src/app/(marketing)/pricing/page.tsx` and `frontend/src/app/(marketing)/demo/page.tsx` are still minimal placeholders and are the most obvious gaps for this story.
- `frontend/src/app/globals.css` already encodes the agreed design tokens and most of the marketing shell styling. Reuse and extend these classes instead of creating disconnected inline styles or a separate styling system.
- `frontend/src/components/marketing/site-header.tsx`, `frontend/src/components/ui/button-link.tsx`, and `frontend/src/components/ui/section-card.tsx` already provide the public navigation and reusable primitives for the marketing surfaces.

### Technical Requirements

- Stay within the existing frontend stack:
  - `next@16.2.0`
  - `react@19.2.0`
  - `typescript@5.8.3`
  - `eslint-config-next@16.2.0`
  - `@tanstack/react-query@5.87.4` is already installed, but it is not required for this story’s public pages. [Source: /Users/dane/dev/kotobuddy/frontend/package.json]
- Use the App Router file conventions already established in the scaffold. Public pages should remain in `frontend/src/app/(marketing)/...`, with `page.tsx` files for routable pages and a shared `layout.tsx` for group-level layout concerns. [Source: /Users/dane/dev/kotobuddy/frontend/src/app/(marketing)/layout.tsx]
- Keep any metadata implementation aligned with Next.js static metadata exports from `layout.tsx` or `page.tsx`, rather than ad hoc `<head>` manipulation. [Source: https://nextjs.org/docs/app/api-reference/functions/generate-metadata]

### Architecture Compliance

- Do not move business logic into public presentation components. Story 1.1 should remain largely content, layout, navigation, and static UX work. Later auth/billing stories will handle live product logic. [Source: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md#implementation-patterns--consistency-rules]
- Preserve the route-group separation between marketing, auth, and authenticated app shells. This story should not collapse or blur those route boundaries. [Source: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md#project-structure--boundaries]
- Build on the existing scaffold instead of regenerating frontend foundations. This is explicitly called out in the epics file and should constrain implementation choices. [Source: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md#additional-requirements]

### Library / Framework Requirements

- Use `next/link` for internal navigation as the current scaffold already does. Do not replace navigation with raw anchor tags for internal routes. [Source: /Users/dane/dev/kotobuddy/frontend/src/components/marketing/site-header.tsx]
- Continue using server components by default for public marketing pages unless a specific client-side interaction requires otherwise. The current marketing pages are simple server components and this story does not need client-only state by default. [Inference from current code and Next.js App Router conventions]
- Keep the design-token-driven CSS model in `globals.css`; do not introduce a new styling framework or parallel token system in this story. [Source: /Users/dane/dev/kotobuddy/frontend/src/app/globals.css]

### File Structure Requirements

- Primary update targets:
  - `frontend/src/app/(marketing)/layout.tsx`
  - `frontend/src/app/(marketing)/page.tsx`
  - `frontend/src/app/(marketing)/pricing/page.tsx`
  - `frontend/src/app/(marketing)/demo/page.tsx`
  - `frontend/src/components/marketing/site-header.tsx`
  - `frontend/src/app/globals.css`
- Secondary update targets only if genuinely needed:
  - `frontend/src/components/ui/button-link.tsx`
  - `frontend/src/components/ui/section-card.tsx`
  - `frontend/src/app/layout.tsx` for metadata tightening only
- Avoid touching backend files for this story.
- Avoid introducing unrelated shared abstractions if the existing UI primitives are sufficient.

### Testing Requirements

- Follow the project’s current pragmatic baseline: verify the implemented marketing pages with the available frontend checks once dependencies are installed.
- Because the repo does not yet include a dedicated frontend component-test runner, do not spend this story inventing a large testing harness unless it becomes truly necessary for implementation.
- At minimum, the implementing agent should run:
  - `npm --prefix frontend run lint`
  - `npm --prefix frontend run build` or equivalent type-safe production verification if dependencies are installed
- If runtime verification is possible, visually check the public pages in the browser at desktop and mobile widths.

### Project Structure Notes

- This story aligns cleanly with the unified project structure. It lives entirely under the public marketing surface described in the architecture:
  - `frontend/src/app/(marketing)/`
  - `frontend/src/components/marketing/`
  - `frontend/src/components/ui/`
- There is no detected conflict between current scaffold files and the story scope. The main caution is to preserve the existing route-group and design-token direction rather than replacing them with a new organizational pattern.

### Git Intelligence Summary

- Recent commit pattern:
  - `6654ae5 chore: scaffold kotobuddy app foundation`
- Actionable takeaway:
  - The scaffold commit created the exact files this story should extend. The implementing agent should treat that commit as the baseline and continue its patterns rather than rethinking the public app shell from scratch. [Source: `git show --stat --name-only HEAD`]

### Latest Tech Information

- Next.js App Router remains the active routing model for this frontend, and the current docs describe route groups as an organizational convention that does not affect the URL path. That supports the existing `(marketing)` grouping and is a reason to preserve it. [Source: https://nextjs.org/docs/app/building-your-application/routing/route-groups]
- Next.js App Router pages and layouts still use file conventions where `page.tsx` makes a route publicly accessible and `layout.tsx` shares UI across the segment. That reinforces the current layout/page split already present in the scaffold. [Source: https://nextjs.org/docs/14/app/building-your-application/routing/pages-and-layouts]
- App Router documentation describes the router as file-system based and built around server components, Suspense, and route conventions. For this story, that means public pages can stay simple, static, and server-first unless a clear client-side need appears. [Source: https://nextjs.org/docs/app]

### Project Context Reference

- The project-context artifact currently contains no additional implementation guidance beyond what is already represented in the PRD, architecture, and UX documents. No extra story-specific constraints were recovered from that file.

### References

- Story requirements: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/epics.md
- PRD marketing + gating scope: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
- Architecture boundaries and structure: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
- UX design contract: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/DESIGN.md
- UX interaction spine: /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/EXPERIENCE.md
- Current scaffold files:
  - /Users/dane/dev/kotobuddy/frontend/src/app/(marketing)/layout.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(marketing)/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(marketing)/pricing/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/(marketing)/demo/page.tsx
  - /Users/dane/dev/kotobuddy/frontend/src/app/globals.css
  - /Users/dane/dev/kotobuddy/frontend/src/components/marketing/site-header.tsx
  - /Users/dane/dev/kotobuddy/frontend/package.json
- Official docs:
  - https://nextjs.org/docs/app/building-your-application/routing/route-groups
  - https://nextjs.org/docs/14/app/building-your-application/routing/pages-and-layouts
  - https://nextjs.org/docs/app
  - https://nextjs.org/docs/app/api-reference/functions/generate-metadata

## Dev Agent Record

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `git log --oneline -5`
- `git show --stat --name-only HEAD`
- `npm --prefix frontend run lint`
- `npm --prefix frontend run build`

### Completion Notes List

- Extended the existing marketing route group rather than regenerating it, adding stronger landing-page acquisition copy, a public walkthrough, and a real pricing surface that matches the reading-first UX direction.
- Added a temporary frontend proxy gate for authenticated study routes so the product workflow is not publicly usable before the auth and entitlement stories land.
- Fixed scaffold-level frontend issues that blocked validation, including missing `AuthShell` imports on auth pages, deprecated TypeScript path configuration, and Next/Eslint config cleanup needed for a clean lint/build pass.
- Validation completed with `npm --prefix frontend run lint` and `npm --prefix frontend run build`.
- Browser-based visual verification was not run in this story; validation relied on successful static production build and lint checks.

### File List

- package-lock.json
- frontend/eslint.config.mjs
- frontend/next-env.d.ts
- frontend/postcss.config.mjs
- frontend/tsconfig.json
- frontend/src/app/(auth)/forgot-password/page.tsx
- frontend/src/app/(auth)/login/page.tsx
- frontend/src/app/(auth)/register/page.tsx
- frontend/src/app/(auth)/reset-password/page.tsx
- frontend/src/app/(marketing)/layout.tsx
- frontend/src/app/(marketing)/page.tsx
- frontend/src/app/(marketing)/pricing/page.tsx
- frontend/src/app/(marketing)/demo/page.tsx
- frontend/src/components/marketing/site-header.tsx
- frontend/src/app/globals.css
- frontend/src/proxy.ts

### Change Log

- Expanded the public marketing shell, landing page, pricing page, and walkthrough page to meet Story 1.1 acquisition and gating requirements.
- Added a temporary protected-route proxy so app study surfaces redirect to `/login` until later auth and billing stories are implemented.
- Cleaned frontend configuration and imports so the scaffold passes lint and production build verification.
