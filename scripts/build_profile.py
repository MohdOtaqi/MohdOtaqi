"""Render the profile's hero, release board and ZagTrader SVGs from profile.json.

Writes assets/{hero,board,zag}-{light,dark}.svg. The README shows the variant
that matches the visitor's GitHub theme through <picture>. To change a status,
edit profile.json and run:  python scripts/build_profile.py
"""
import datetime as dt
import json
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
W = 836

THEMES = {
    "light": {"text": "#1F2328", "muted": "#59636E", "border": "#D1D9E0", "accent": "#0E7490", "steel": "#57606A"},
    "dark": {"text": "#F0F6FC", "muted": "#9198A1", "border": "#3D444D", "accent": "#00F2FE", "steel": "#94A3B8"},
}

# Lane colour: products that are out (live, testing) take the accent; building takes steel.
LANE_TONE = {"live": "accent", "testing": "accent", "building": "steel"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def counts(data):
    return {lane["key"]: sum(item.get("count", 1) for item in lane["items"]) for lane in data["lanes"]}


def wrap(text, max_chars, lists=True):
    """Greedy wrap. A " · " list breaks only between entries, so a name like
    "Shawarma Street" stays whole; the separator ends the line it follows."""
    sep = " · " if lists and " · " in text else " "
    tokens = text.split(sep)
    lines, cur = [], ""
    for i, tok in enumerate(tokens):
        tail = "" if i == len(tokens) - 1 else sep.rstrip()
        trial = f"{cur}{' ' if sep == ' · ' else sep}{tok}{tail}" if cur else f"{tok}{tail}"
        if len(trial) <= max_chars or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = f"{tok}{tail}"
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def _svg(h, label, body, w=W):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}">\n<title>{esc(label)}</title>\n{body}\n</svg>\n')


def _fade(begin):
    return (f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{begin:.2f}s" fill="freeze"/>')


def render_hero(data, theme):
    t = THEMES[theme]
    c = counts(data)
    stats = [(c.get("live", 0), "LIVE", t["accent"]), (c.get("testing", 0), "IN TESTING", t["accent"]),
             (c.get("building", 0), "BUILDING", t["steel"])]
    cols = []
    for i, (n, label, col) in enumerate(stats):
        x = W - (len(stats) - 1 - i) * 112
        cols.append(
            f'<g opacity="0">{_fade(0.2 + i * 0.12)}'
            f'<text x="{x}" y="58" text-anchor="end" font-family="{MONO}" font-size="36" font-weight="700" fill="{col}">{n}</text>'
            f'<text x="{x}" y="82" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["muted"]}">{label}</text></g>')
    body = (
        f'<text x="0" y="56" font-family="{SANS}" font-size="48" font-weight="700" letter-spacing="-1.5" fill="{t["text"]}">{esc(data["name"])}</text>\n'
        f'<text x="0" y="106" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{esc(data["tagline"])}</text>\n'
        + "\n".join(cols) +
        f'\n<rect x="0" y="128" width="{W}" height="2" fill="{t["text"]}"/>')
    label = f'{data["name"]}: {c.get("live", 0)} live, {c.get("testing", 0)} in testing, {c.get("building", 0)} building'
    return _svg(132, label, body)


def render_board(data, theme, today=None):
    t = THEMES[theme]
    today = today or dt.date.today()
    gap = 28
    col_w = (W - gap * 2) / 3
    name_chars, what_chars = 22, 32
    parts = [
        f'<text x="0" y="16" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t["muted"]}">RELEASE BOARD</text>',
        f'<text x="{W}" y="16" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t["muted"]}">UPDATED {today.strftime("%b %Y").upper()}</text>',
    ]
    bottom = 0
    for li, lane in enumerate(data["lanes"]):
        x = li * (col_w + gap)
        col = t[LANE_TONE.get(lane["key"], "steel")]
        pulse = ('<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>'
                 if lane["key"] == "live" else "")
        parts.append(f'<rect x="{x:.1f}" y="34" width="{col_w:.1f}" height="3" fill="{col}"/>')
        parts.append(f'<circle cx="{x + 5:.1f}" cy="57" r="4.5" fill="{col}">{pulse}</circle>')
        parts.append(f'<text x="{x + 17:.1f}" y="62" font-family="{MONO}" font-size="13" font-weight="700" '
                     f'letter-spacing="1.5" fill="{col}">{esc(lane["label"])}</text>')
        y = 96
        for ii, item in enumerate(lane["items"]):
            g = [f'<g opacity="0">{_fade(0.3 + li * 0.15 + ii * 0.08)}']
            for line in wrap(item["name"], name_chars):
                g.append(f'<text x="{x:.1f}" y="{y}" font-family="{SANS}" font-size="20" font-weight="700" fill="{t["text"]}">{esc(line)}</text>')
                y += 25
            y += 1
            for line in wrap(item["what"], what_chars):
                g.append(f'<text x="{x:.1f}" y="{y}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(line)}</text>')
                y += 21
            g.append('</g>')
            parts.append("".join(g))
            y += 2
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{col_w:.1f}" height="1" fill="{t["border"]}"/>')
            y += 30
        bottom = max(bottom, y)
    c = counts(data)
    label = f'Release board: {c.get("live", 0)} live, {c.get("testing", 0)} in testing, {c.get("building", 0)} building'
    return _svg(int(bottom - 14), label, "\n".join(parts))


def render_zag(data, theme):
    t = THEMES[theme]
    row_h = 50
    parts = []
    for i, r in enumerate(data["zagtrader"]):
        y = i * row_h
        parts.append(
            f'<g opacity="0">{_fade(0.2 + i * 0.1)}'
            f'<text x="0" y="{y + 31}" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["text"]}">{esc(r["name"])}</text>'
            f'<text x="214" y="{y + 31}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(r["what"])}</text>'
            f'<text x="{W}" y="{y + 31}" text-anchor="end" font-family="{MONO}" font-size="12.5" font-weight="700" '
            f'letter-spacing="1" fill="{t["steel"]}">{esc(r["proof"])}</text></g>')
        if i < len(data["zagtrader"]) - 1:
            parts.append(f'<rect x="0" y="{y + row_h - 1}" width="{W}" height="1" fill="{t["border"]}"/>')
    h = max(row_h, len(data["zagtrader"]) * row_h)
    return _svg(h, "ZagTrader systems: " + ", ".join(r["name"] for r in data["zagtrader"]), "\n".join(parts))


# ---- narrow (phone) variants: one column, 420 wide so text stays ~80 % size on a 390 px screen

NW = 420


def render_hero_narrow(data, theme):
    t = THEMES[theme]
    c = counts(data)
    parts = [f'<text x="0" y="42" font-family="{SANS}" font-size="38" font-weight="700" letter-spacing="-1" fill="{t["text"]}">{esc(data["name"])}</text>']
    y = 74
    for line in wrap(data["tagline"], 40, lists=False):
        parts.append(f'<text x="0" y="{y}" font-family="{SANS}" font-size="17" fill="{t["muted"]}">{esc(line)}</text>')
        y += 23
    y += 22
    stats = [(c.get("live", 0), "LIVE", t["accent"]), (c.get("testing", 0), "IN TESTING", t["accent"]),
             (c.get("building", 0), "BUILDING", t["steel"])]
    for i, (n, label, col) in enumerate(stats):
        x = i * 140
        parts.append(
            f'<g opacity="0">{_fade(0.2 + i * 0.12)}'
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="32" font-weight="700" fill="{col}">{n}</text>'
            f'<text x="{x}" y="{y + 22}" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["muted"]}">{label}</text></g>')
    y += 42
    parts.append(f'<rect x="0" y="{y}" width="{NW}" height="2" fill="{t["text"]}"/>')
    label = f'{data["name"]}: {c.get("live", 0)} live, {c.get("testing", 0)} in testing, {c.get("building", 0)} building'
    return _svg(y + 4, label, "\n".join(parts), NW)


def render_board_narrow(data, theme, today=None):
    t = THEMES[theme]
    today = today or dt.date.today()
    parts = [
        f'<text x="0" y="16" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t["muted"]}">RELEASE BOARD</text>',
        f'<text x="{NW}" y="16" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t["muted"]}">UPDATED {today.strftime("%b %Y").upper()}</text>',
    ]
    y = 34
    for li, lane in enumerate(data["lanes"]):
        col = t[LANE_TONE.get(lane["key"], "steel")]
        pulse = ('<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>'
                 if lane["key"] == "live" else "")
        parts.append(f'<rect x="0" y="{y}" width="{NW}" height="3" fill="{col}"/>')
        parts.append(f'<circle cx="5" cy="{y + 23}" r="4.5" fill="{col}">{pulse}</circle>')
        parts.append(f'<text x="17" y="{y + 28}" font-family="{MONO}" font-size="13" font-weight="700" '
                     f'letter-spacing="1.5" fill="{col}">{esc(lane["label"])}</text>')
        y += 62
        for ii, item in enumerate(lane["items"]):
            g = [f'<g opacity="0">{_fade(0.3 + li * 0.15 + ii * 0.08)}']
            for line in wrap(item["name"], 34):
                g.append(f'<text x="0" y="{y}" font-family="{SANS}" font-size="20" font-weight="700" fill="{t["text"]}">{esc(line)}</text>')
                y += 25
            y += 1
            for line in wrap(item["what"], 44):
                g.append(f'<text x="0" y="{y}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(line)}</text>')
                y += 21
            g.append('</g>')
            parts.append("".join(g))
            if ii < len(lane["items"]) - 1:
                parts.append(f'<rect x="0" y="{y + 2}" width="{NW}" height="1" fill="{t["border"]}"/>')
            y += 30
        y += 14
    c = counts(data)
    label = f'Release board: {c.get("live", 0)} live, {c.get("testing", 0)} in testing, {c.get("building", 0)} building'
    return _svg(y - 40, label, "\n".join(parts), NW)


def render_zag_narrow(data, theme):
    t = THEMES[theme]
    parts = []
    y = 0
    rows = data["zagtrader"]
    for i, r in enumerate(rows):
        g = [f'<g opacity="0">{_fade(0.2 + i * 0.1)}',
             f'<text x="0" y="{y + 28}" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["text"]}">{esc(r["name"])}</text>',
             f'<text x="{NW}" y="{y + 28}" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" '
             f'letter-spacing="1" fill="{t["steel"]}">{esc(r["proof"])}</text>']
        y += 28
        for line in wrap(r["what"], 46, lists=False):
            y += 22
            g.append(f'<text x="0" y="{y}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(line)}</text>')
        g.append('</g>')
        parts.append("".join(g))
        y += 16
        if i < len(rows) - 1:
            parts.append(f'<rect x="0" y="{y}" width="{NW}" height="1" fill="{t["border"]}"/>')
    return _svg(max(y, 50), "ZagTrader systems: " + ", ".join(r["name"] for r in rows), "\n".join(parts), NW)


RENDERS = (("hero", render_hero), ("board", render_board), ("zag", render_zag),
           ("hero-narrow", render_hero_narrow), ("board-narrow", render_board_narrow),
           ("zag-narrow", render_zag_narrow))


def main():
    data = load(os.path.join(ROOT, "profile.json"))
    os.makedirs(ASSETS, exist_ok=True)
    for theme in THEMES:
        for name, render in RENDERS:
            path = os.path.join(ASSETS, f"{name}-{theme}.svg")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(render(data, theme))
            print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
