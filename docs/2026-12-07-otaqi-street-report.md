# Profile refresh: Otaqi Street (2026-12-07)

The B2 release board was clean but felt like a dashboard. Mohammad asked for something "lovely and alive, not professional". The pipeline, departures-board and terminal concepts (H/I/J) were rejected as dull, so the top of the profile is now an illustrated street.

## What it is
- **Every app is a shop** on a little Amman street, read from `profile.json`:
  - **open** shop (striped awning, glowing OPEN sign, plant) = live
  - **"soon"** note and a flickering window = in testing
  - **scaffolding**, hazard barrier and a swinging crane = building
  - A grouped games line becomes one shop, signed "5 games" or "4 games". The README alt text lists every game by name.
- **Ambient life:** a rooftop cat that flicks its tail and blinks, a taxi and a delivery scooter driving past, birds, drifting clouds, water tanks and satellite dishes, and hills of small houses with a dome and minaret.
- **Day and night:** light-theme visitors see the street by day with a spinning sun. Dark-theme visitors see it at night, with lit windows, twinkling stars, a crescent moon, a shooting star, glowing street lamps, a neon OPEN sign and taxi headlights.
- **Entrance:** the buildings pop up one after another like a pop-up book.
- **Phones (≤ 600 px):** `street-narrow-*` is 420 wide with two terraced streets. Live and testing shops sit on the upper street; the shops being built sit below a limestone wall with swaying bougainvillea. This keeps the signs readable.
- Respects `prefers-reduced-motion`.

## How it's built
- `scripts/build_street.py`:
  - `render_street(data, theme, narrow)` holds the WIDE and NARROW layouts, both seeded with `random.Random(11)`, so the output is deterministic and the daily Action only commits real changes.
  - Pure SVG and CSS keyframes: no script, no foreignObject. Both animate inside GitHub's `<img>`.
- `scripts/build_profile.py` now renders only the ZagTrader table and holds the shared helpers (`load`, `counts`, `wrap`, `esc`). The hero and board renderers and their assets are gone.
- The `stats` workflow runs the tests, then `build_stats.py`, `build_profile.py` and `build_street.py`.
- `tests/test_build_street.py` checks:
  - valid XML with no script or foreignObject
  - a reduced-motion rule
  - one sign per app
  - legend counts taken from the data
  - widths
  - sun by day and stars at night
  - determinism
  - escaping

## Unchanged
ZagTrader table, "Earlier" line, activity heatmap with pulses, the snake, Stack and Honors.

## Pending
January 2027: the Samsung switch to "Previously at ZagTrader", after an HR wording check.
