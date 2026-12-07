# Profile README — B2 "Release board" design (2026-12-07)

## Intent
Mohammad wants github.com/MohdOtaqi to show what he is building now and to look cleaner. He picked **B2** from the options canvas (https://claude.ai/artifact/4ZA33BChjXk8PG1KiLbFfH): a release board, no dark boxes, matched to GitHub's light and dark page.

## Goals
- Current work on the page: Sudur (live on both stores), n0tmot.com, Owzy, Wird, MOT app, 9 games, Mabsim, Wared, ShieldKin, Ameno; ZagTrader systems incl. ZT-AMTP and connectors.
- Looks native in GitHub light AND dark mode (each visitor's theme picks the variant via `<picture>` + `prefers-color-scheme`).
- Updating a status = editing one JSON file; an Action or a local run redraws the SVGs.

## Non-goals / anti-goals
- No Samsung mention until he starts (latest 3 Jan 2027); ZagTrader stays current.
- No invented numbers. Every fact comes from `portfolio/src/lib/data.ts` (2026-12-07).
- No dark panels, no rainbow accents, no third-party widgets.

## Layout (top to bottom), as on the B2 artboard
1. **Hero SVG**: name, one line "Software Engineer · fintech by day, my own apps by night · Amman", three counters LIVE / IN TESTING / BUILDING computed from the board data (today 2 / 8 / 8), heavy rule under it.
2. Markdown line of links: Portfolio · LinkedIn · Email · sudur.app · n0tmot.com.
3. Markdown bio (B2 wording).
4. **Board SVG**: "RELEASE BOARD · UPDATED <MON YYYY>", three lanes (LIVE pulse dot, IN TESTING, BUILDING), items name + one line.
5. `## At ZagTrader` + **ZagTrader SVG**: 5 rows name | what | proof.
6. Markdown "Earlier:" line.
7. `## Activity` + **stats SVG** restyled: transparent ground, one accent, light + dark variants.
8. `<details>` Stack & tooling (closed; Hetzner → Contabo), `<details open>` Honors & certifications.

## Colours
Dark: text #F0F6FC, muted #9198A1, border #3D444D, accent #00F2FE, steel #94A3B8.
Light: text #1F2328, muted #59636E, border #D1D9E0, accent #0E7490, steel #57606A.
Fonts: system sans + ui-monospace. SMIL only for motion (pulse dot, fade-in).

## Approaches considered
- A/A2 ledger rows, C statement, D–G playful heroes: shown, not picked.
- B (dark panels): replaced by B2 for theme matching.

## Removed
marquee.svg, row-*.svg, footer.svg, hero.svg (old), stats.svg (replaced by -light/-dark), snake workflow + its README block (not in B2), "How this profile is built" section, colour badges.

## Left to the builder
Exact text wrapping, row heights and font sizes inside the SVGs, within the artboard's look.
