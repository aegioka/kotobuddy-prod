# Kotobuddy

Kotobuddy is a Japanese reading and study SaaS that turns user-supplied text
into an interactive reading surface, saved study library, and spaced-repetition
review workflow.

## Workspace Layout

- `frontend/` — Next.js 16 App Router web application
- `backend/` — FastAPI backend, domain services, and language engine boundary
- `_bmad-output/planning-artifacts/` — PRD, architecture, and UX source docs

## Current Status

This repository is scaffolded from the agreed architecture and UX specs. The
next implementation slices are:

1. Bootstrap local frontend and backend runtime setup
2. Add backend settings, database, and session foundations
3. Add frontend marketing, auth shell, and dashboard shell
4. Implement auth and billing integration
5. Implement reader analysis flow

## Source of Truth

- PRD: `_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md`
- Architecture: `_bmad-output/planning-artifacts/architecture.md`
- UX: `_bmad-output/planning-artifacts/ux-designs/ux-kotobuddy-2026-06-05/`
