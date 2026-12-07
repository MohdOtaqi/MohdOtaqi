"""Render assets/stats-{light,dark}.svg from GitHub's public contribution calendar.

Self-hosted replacement for third-party README widgets. Reads
https://github.com/users/<login>/contributions — the same HTML that backs the
graph on the profile page. That endpoint needs no authentication and already
includes private-repo contributions (they show publicly because "include
private contributions on my profile" is enabled), so this runs on a bare
GitHub Actions runner with no PAT and no secrets.

Shading uses GitHub's own data-level values, so the heatmap matches the real
graph rather than re-deriving its own thresholds.

Run by .github/workflows/stats.yml.
"""

import datetime as dt
import os
import re
import urllib.request

LOGIN = os.environ.get("GH_LOGIN", "MohdOtaqi")
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

CELL_RE = re.compile(r'<td\b[^>]*class="ContributionCalendar-day"[^>]*>', re.I)
TIP_RE = re.compile(r'<tool-tip\b[^>]*\bfor="(contribution-day-component-[\d-]+)"[^>]*>(.*?)</tool-tip>', re.I | re.S)
TOTAL_RE = re.compile(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', re.I)


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % name, tag)
    return m.group(1) if m else None


def fetch(login):
    req = urllib.request.Request(
        f"https://github.com/users/{login}/contributions",
        headers={"User-Agent": "mohdotaqi-profile-stats", "Accept": "text/html"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(html):
    counts = {}
    for cid, text in TIP_RE.findall(html):
        m = re.match(r"\s*([\d,]+)\s+contribution", text.strip())
        counts[cid] = int(m.group(1).replace(",", "")) if m else 0

    days = []
    for tag in CELL_RE.findall(html):
        date, cid = attr(tag, "data-date"), attr(tag, "id")
        if not date or not cid:
            continue
        wd, wk = cid.rsplit("-", 2)[-2:]
        days.append({
            "date": date,
            "level": int(attr(tag, "data-level") or 0),
            "count": counts.get(cid, 0),
            "weekday": int(wd),
            "week": int(wk),
        })
    if not days:
        raise SystemExit("no contribution cells found — GitHub markup may have changed")

    days.sort(key=lambda d: d["date"])
    m = TOTAL_RE.search(html)
    total = int(m.group(1).replace(",", "")) if m else sum(d["count"] for d in days)
    return days, total


def streaks(days):
    """(current, longest). Today is skipped rather than breaking a live streak."""
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)

    today = dt.date.today().isoformat()
    cur = 0
    for d in reversed(days):
        if d["date"] > today:
            continue
        if d["count"] > 0:
            cur += 1
        elif d["date"] == today:
            continue          # today may simply not have happened yet
        else:
            break
    return cur, longest


THEMES = {
    "light": {"text": "#1F2328", "muted": "#59636E", "border": "#D1D9E0", "accent": "#0E7490",
              "levels": ["#EFF2F5", "#B6E3EC", "#5BB8CB", "#1E8FA6", "#0E7490"]},
    "dark": {"text": "#F0F6FC", "muted": "#9198A1", "border": "#3D444D", "accent": "#00F2FE",
             "levels": ["#161B22", "#0D5A6E", "#009CB6", "#00CFE8", "#00F2FE"]},
}


def build(days, total, theme, narrow=False):
    """narrow=True: 420-wide phone variant, last 26 weeks, tiles in a 2x2 grid.
    Totals and streaks always cover the full year."""
    t = THEMES[theme]
    levels = t["levels"]
    weeks = {}
    for d in days:
        weeks.setdefault(d["week"], []).append(d)
    week_keys = sorted(weeks)

    cur, longest = streaks(days)
    active = sum(1 for d in days if d["count"] > 0)

    if narrow:
        week_keys = week_keys[-26:]
        W, CELL, GAP, per_row = 420, 12.6, 3.5, 2
    else:
        W, CELL, GAP, per_row = 836, 11.5, 3.3, 4
    step = CELL + GAP
    gy = 122 + (84 if narrow else 0)
    H = round(gy + 7 * step + 42)
    shown = [d for wk in week_keys for d in weeks[wk]]

    tiles = [
        (f"{total:,}", "CONTRIBUTIONS / YEAR", t["accent"]),
        (f"{cur}", "CURRENT STREAK (DAYS)", t["text"]),
        (f"{longest}", "LONGEST STREAK (DAYS)", t["text"]),
        (f"{active}", "ACTIVE DAYS / YEAR", t["text"]),
    ]
    tw = W / per_row
    tile_svg = []
    for i, (val, label, col) in enumerate(tiles):
        x, ty = (i % per_row) * tw, (i // per_row) * 84
        tile_svg.append(
            f'<g transform="translate({x:.1f} {ty})" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{0.1 + i * 0.12:.2f}s" fill="freeze"/>'
            f'<rect width="{tw - 16:.1f}" height="2" fill="{t["accent"] if i == 0 else t["border"]}"/>'
            f'<text x="0" y="44" font-family="{MONO}" font-size="30" font-weight="700" fill="{col}">{val}</text>'
            f'<text x="0" y="66" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{t["muted"]}">{label}</text>'
            f'<circle cx="{tw - 26:.1f}" cy="30" r="3.5" fill="{t["accent"]}">'
            f'<animate attributeName="opacity" values="1;0.2;1" dur="{2.0 + i * 0.3:.1f}s" repeatCount="indefinite"/></circle>'
            f'</g>')

    cells = []
    for col_i, wk in enumerate(week_keys):
        inner = []
        for d in weeks[wk]:
            y = d["weekday"] * step
            pulse = ''
            if d["level"] == 4:
                pulse = (f'<animate attributeName="opacity" values="1;0.55;1" dur="3.6s" '
                         f'begin="{(col_i % 7) * 0.4:.1f}s" repeatCount="indefinite"/>')
            inner.append(f'<rect y="{y:.1f}" width="{CELL}" height="{CELL}" rx="2.5" '
                         f'fill="{levels[d["level"]]}">{pulse}</rect>')
        cells.append(
            f'<g transform="translate({col_i * step:.1f} 0)" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.45s" '
            f'begin="{0.55 + col_i * 0.014:.2f}s" fill="freeze"/>'
            f'{"".join(inner)}</g>')

    months, seen = [], set()
    for col_i, wk in enumerate(week_keys):
        d = dt.date.fromisoformat(weeks[wk][0]["date"])
        key = (d.year, d.month)
        if d.day <= 7 and key not in seen and col_i * step + 26 <= W:
            seen.add(key)
            months.append(
                f'<text x="{col_i * step:.1f}" y="-8" font-family="{MONO}" font-size="10.5" '
                f'letter-spacing="1.2" fill="{t["muted"]}">{d.strftime("%b").upper()}</text>')

    legend_x = W - 150
    legend = "".join(
        f'<rect x="{legend_x + 40 + i * 15:.1f}" y="{H - 13}" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(levels))

    span = (f'{dt.date.fromisoformat(shown[0]["date"]).strftime("%b %Y").upper()} &#8594; '
            f'{dt.date.fromisoformat(shown[-1]["date"]).strftime("%b %Y").upper()}')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub activity: {total} contributions in the last year">
  <title>GitHub activity</title>
  {"".join(tile_svg)}
  <g transform="translate(0 {gy})">
    {"".join(months)}
    {"".join(cells)}
  </g>
  <text x="0" y="{H - 3}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{t["muted"]}">{span}</text>
  <text x="{legend_x}" y="{H - 3}" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{t["muted"]}">LESS</text>
  {legend}
  <text x="{legend_x + 40 + 5 * 15 + 4:.1f}" y="{H - 3}" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{t["muted"]}">MORE</text>
</svg>
'''


if __name__ == "__main__":
    days, total = parse(fetch(LOGIN))
    os.makedirs(ASSETS, exist_ok=True)
    for theme in THEMES:
        for narrow in (False, True):
            out = os.path.join(ASSETS, f"stats{'-narrow' if narrow else ''}-{theme}.svg")
            svg = build(days, total, theme, narrow)
            with open(out, "w", encoding="utf-8", newline="\n") as f:
                f.write(svg)
            print(f"wrote {out}: {len(days)} days, {total:,} contributions, {len(svg)} bytes")
