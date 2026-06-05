---
name: Kotobuddy
description: Japanese reading and study SaaS for turning user-supplied text into a calm, interactive, reviewable study surface.
status: final
sources:
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/prds/prd-kotobuddy-2026-06-05/prd.md
  - /Users/dane/dev/kotobuddy/_bmad-output/planning-artifacts/architecture.md
updated: 2026-06-05
colors:
  surface-paper: '#F7F3EA'
  surface-raised: '#FFFCF6'
  surface-panel: '#EEE7D8'
  surface-ink: '#191714'
  ink-primary: '#191714'
  ink-secondary: '#61584C'
  ink-muted: '#8B8174'
  border-hairline: '#D7CDBF'
  primary: '#255D8B'
  on-primary: '#F8FBFF'
  secondary: '#C96B3D'
  on-secondary: '#FFF7F2'
  token-highlight: '#F0D8A7'
  token-hover: '#E8EEF4'
  success: '#5E7763'
  warning: '#A56826'
  error: '#A53E2B'
  surface-paper-dark: '#151311'
  surface-raised-dark: '#211E1A'
  surface-panel-dark: '#2B2621'
  surface-ink-dark: '#F5F0E7'
  ink-primary-dark: '#F5F0E7'
  ink-secondary-dark: '#C4BAAB'
  ink-muted-dark: '#968C80'
  border-hairline-dark: '#3B352E'
  primary-dark: '#76A6D0'
  on-primary-dark: '#122536'
  secondary-dark: '#E39A72'
  on-secondary-dark: '#351B10'
  token-highlight-dark: '#705C35'
  token-hover-dark: '#24303A'
  success-dark: '#9FB59A'
typography:
  display:
    fontFamily: '"Cormorant Garamond", "Noto Serif JP", serif'
    fontSize: 48px
    fontWeight: '500'
    lineHeight: '1.05'
    letterSpacing: -0.02em
  display-sm:
    fontFamily: '"Cormorant Garamond", "Noto Serif JP", serif'
    fontSize: 32px
    fontWeight: '500'
    lineHeight: '1.1'
  heading:
    fontFamily: '"IBM Plex Sans", "Noto Sans JP", sans-serif'
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.2'
  body:
    fontFamily: '"IBM Plex Sans", "Noto Sans JP", sans-serif'
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.65'
  body-lg:
    fontFamily: '"IBM Plex Sans", "Noto Sans JP", sans-serif'
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.7'
  reader-japanese:
    fontFamily: '"Noto Serif JP", serif'
    fontSize: 24px
    fontWeight: '400'
    lineHeight: '1.95'
  reader-meta:
    fontFamily: '"IBM Plex Sans", "Noto Sans JP", sans-serif'
    fontSize: 14px
    fontWeight: '500'
    lineHeight: '1.4'
    letterSpacing: 0.02em
  label:
    fontFamily: '"IBM Plex Sans", "Noto Sans JP", sans-serif'
    fontSize: 12px
    fontWeight: '600'
    lineHeight: '1.3'
    letterSpacing: 0.08em
rounded:
  sm: 6px
  md: 10px
  lg: 16px
  xl: 24px
  full: 9999px
spacing:
  '1': 4px
  '2': 8px
  '3': 12px
  '4': 16px
  '5': 24px
  '6': 32px
  '7': 48px
  gutter-mobile: 20px
  gutter-desktop: 40px
  reader-max-width: 760px
  dashboard-gap: 28px
components:
  button-primary:
    background: '{colors.primary}'
    foreground: '{colors.on-primary}'
    radius: '{rounded.md}'
  button-secondary:
    background: '{colors.secondary}'
    foreground: '{colors.on-secondary}'
    radius: '{rounded.md}'
  reader-token:
    foreground: '{colors.ink-primary}'
    hoverBackground: '{colors.token-hover}'
    radius: '{rounded.sm}'
  reader-token-active:
    background: '{colors.token-highlight}'
    foreground: '{colors.ink-primary}'
    radius: '{rounded.sm}'
  token-detail-panel:
    background: '{colors.surface-raised}'
    border: '{colors.border-hairline}'
    radius: '{rounded.lg}'
  folder-card:
    background: '{colors.surface-panel}'
    foreground: '{colors.ink-primary}'
    radius: '{rounded.lg}'
  review-card:
    background: '{colors.surface-raised}'
    foreground: '{colors.ink-primary}'
    radius: '{rounded.xl}'
  dashboard-rail:
    background: '{colors.surface-panel}'
    radius: '{rounded.lg}'
  paywall-callout:
    background: '{colors.surface-panel}'
    border: '{colors.secondary}'
    radius: '{rounded.lg}'
---

## Brand & Style

Kotobuddy should feel like a serious reading desk, not an ed-tech toy. The product is built for learners who already care enough to bring their own Japanese text, so the visual language should reward intention: quiet surfaces, bookish typography, soft structure, and one or two strong functional accents instead of a rainbow of motivational chrome.

The product posture is "scholarly but warm." It sits between an editorial reading tool and a disciplined SaaS workspace. The interface should feel polished enough to justify payment, but never so optimized for conversion that it overwhelms the reading act. Reading is the center. Billing, dashboard management, and study tools orbit that center.

Avoid the look of generic AI SaaS, coding-dashboard minimalism, or app-store gamification. Kotobuddy should not feel purple, neon, sticky, streak-based, or cute. It should feel literary, practical, and trustworthy.

## Colors

The palette is anchored in paper, ink, and disciplined study accents.

- **Paper (`{colors.surface-paper}` / `{colors.surface-paper-dark}`)** is the main canvas. The light mode should feel like creamy printed stock rather than sterile white. Dark mode should feel like reading in a quiet study rather than on an OLED gaming surface.
- **Ink (`{colors.ink-primary}` / `{colors.ink-primary-dark}`)** carries most hierarchy. Text contrast should come from typography and spacing first, not color overload.
- **Primary blue (`{colors.primary}` / `{colors.primary-dark}`)** is the product's trust color. Use it for primary actions, selected navigation, and subscription or account actions that need clarity without aggression.
- **Secondary ember (`{colors.secondary}` / `{colors.secondary-dark}`)** is used sparingly for "save to study" moments and warm emphasis. It should never become the default chrome color.
- **Token highlight (`{colors.token-highlight}` / `{colors.token-highlight-dark}`)** is reserved for active reading interaction. Its job is to say "this exact word is what you're studying right now."

Avoid gradients, hard black-on-white contrast, heavy success-green dashboards, or color-coded vocabulary status floods. The color system is narrow on purpose.

## Typography

Typography is the main emotional differentiator for Kotobuddy.

- **Display** uses `{typography.display.fontFamily}` for landing headlines, section introductions, and empty-state hero moments. It gives the product a literary posture.
- **Body** and **heading** use `{typography.body.fontFamily}` and `{typography.heading.fontFamily}` for clarity, forms, dashboards, and control surfaces.
- **Reader Japanese** uses `{typography.reader-japanese.fontFamily}` and should preserve comfortable line spacing for dense native text. The reader should look like readable prose first and interactive UI second.
- **Reader meta** and **label** support lexical details, chips, section labels, and utility text. Labels should be disciplined and lightly tracked, never shouty.

Japanese text should never be compressed to make the UI feel denser. Readability is the product.

## Layout & Spacing

Kotobuddy uses a generous, desktop-first reading layout.

- Marketing pages can breathe wider, but authenticated reading and study surfaces should center around `{spacing.reader-max-width}` so text remains comfortable.
- Mobile gutters use `{spacing.gutter-mobile}`; desktop gutters use `{spacing.gutter-desktop}`.
- Major surface transitions such as dashboard sections, reader/header separation, and folder groupings should use `{spacing.dashboard-gap}` or above.
- Detail-heavy panels should stack vertically rather than cramming multiple tools into a busy screen.

The dashboard may be modular, but it should not look like a metrics console. Cards should read more like clearly separated work areas than analytics widgets.

## Elevation & Depth

Depth comes from tonal layering and restraint, not from loud shadow systems.

- Main surfaces sit on `{colors.surface-paper}`.
- Nested work areas such as the dashboard rail, folder cards, and token detail panel use `{colors.surface-panel}` or `{colors.surface-raised}`.
- Shadows should be diffuse and subtle, used mainly to separate overlays and floating reading aids from the base surface.
- Borders use `{colors.border-hairline}` and should feel ghosted rather than assertive.

Avoid stacked card-on-card-on-card hierarchy. Too much depth will make the product feel like workflow software instead of a reading instrument.

## Shapes

Kotobuddy uses softened rectangles, not bubbles or harsh razor-edge geometry.

- Small interactive elements like reader tokens use `{rounded.sm}`.
- Buttons and small cards use `{rounded.md}`.
- Larger panels and folder cards use `{rounded.lg}`.
- Review cards can open slightly wider at `{rounded.xl}` to feel like dedicated study objects.

Pill shapes should be rare and limited to lightweight metadata chips. The product should not drift into consumer-app softness.

## Components

- **Primary button** — `{components.button-primary.background}` fill with `{components.button-primary.foreground}` text and `{components.button-primary.radius}` corners. Used for Generate, Start Trial, Continue Review, and checkout-intent actions.
- **Secondary button** — `{components.button-secondary.background}` with warmer contrast, used for Add to Flashcards and save-adjacent actions when the product wants a more human study cue than the primary trust blue.
- **Reader token** — base token remains visually close to inline text. Hover or focus uses `{components.reader-token.hoverBackground}`. Active selection uses `{components.reader-token-active.background}` and should read like a precise annotation, not a button press.
- **Token detail panel** — `{components.token-detail-panel.background}` surface with hairline border and `{components.token-detail-panel.radius}` corners. This panel is the lexical workbench: lemma, reading, part of speech, definition, and Add to Flashcards.
- **Folder card** — `{components.folder-card.background}` should make book or source grouping feel tangible and organized, especially for serial reading like book pages.
- **Review card** — calm single-focus card with `{components.review-card.background}` and `{components.review-card.radius}`. The review surface should feel less like a quiz engine and more like structured recall.
- **Dashboard rail** — `{components.dashboard-rail.background}` should support overview and navigation modules without overpowering the center of the app.
- **Paywall callout** — `{components.paywall-callout.background}` with a warm border cue. Billing friction should feel firm and respectful, never punitive.

## Do's and Don'ts

| Do | Don't |
|---|---|
| Make the reader feel like prose with precise interactivity | Make every token look like a boxed control |
| Use literary display type sparingly for posture and emphasis | Put serif display type everywhere, including dense utility UI |
| Keep blue for trust/navigation and ember for study/save emphasis | Introduce multiple extra brand colors for every state |
| Let spacing and typography create calm | Fill the dashboard with tiny widgets, counters, and micro-panels |
| Make billing gates clear but dignified | Use guilt-driven lock messaging or manipulative upgrade prompts |
| Let the library feel like a personal study archive | Make folder and text lists look like generic admin tables |
