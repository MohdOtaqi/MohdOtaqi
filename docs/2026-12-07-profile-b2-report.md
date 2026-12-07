# Profile refresh: B2 release board (2026-12-07)

## What changed
- The README is now a **release board**: hero with LIVE / IN TESTING / BUILDING counters, three status lanes, a ZagTrader systems table, an "Earlier" line, and the activity heatmap with the snake. Stack (collapsed) and Honors (open) sit at the bottom.
- **One data file.** `profile.json` holds every lane item and ZagTrader row. The counters are computed from it. A grouped games line counts by its `count` field.
- **Theme-matched.** Every SVG comes in `-light` and `-dark` versions on a transparent background, using GitHub's own text and border colours. The accent is teal `#0E7490` on light and cyan `#00F2FE` on dark; steel marks BUILDING and ZagTrader proof.
- **Phone-sized.** Below 600 px the README serves `*-narrow-*` versions (420 wide, one column; the heatmap shows the last 26 weeks with 2×2 tiles), so text stays readable instead of shrinking to about 40 %.
- **Motion kept.** The LIVE dot pulses, items fade in, the darkest heatmap cells and stat dots pulse, and the snake is back with dots matched to the teal levels.
- Removed: marquee, the per-project row SVGs, the wave footer, the old hero and stats, colour badges, and "How this profile is built". Hetzner → Contabo in the stack table.

## How to update
1. Edit `profile.json` (move an item between lanes, change a line).
2. `python scripts/build_profile.py` (or wait for the daily `stats` Action, which runs the tests, then both builders, and commits `assets/`).
3. `python -m unittest discover -s tests` covers XML validity, no script/foreignObject, escaping, wrapping, counts and the narrow widths.

## Verified
Real github.com pages in Edge at 1280 and 390 px wide, in light and dark. `<picture>` picks the right one of the 4 variants (checked via `currentSrc`). The `stats` and `snake` Actions both passed on main after the merge.

## Pending
- January 2027 (after the Samsung start): change "At ZagTrader" to "Previously at ZagTrader" and add the new role on top. Check the wording with HR first.
- Design and plan: `docs/superpowers/specs/2026-12-07-profile-b2-design.md`, `docs/superpowers/plans/2026-12-07-profile-b2.md`.
