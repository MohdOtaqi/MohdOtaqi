"""Render the ZagTrader systems SVGs from profile.json, plus the shared helpers
(load, counts, wrap, esc) that scripts/build_street.py uses for the street hero.

Writes assets/zag[-narrow]-{light,dark}.svg. The README shows the variant
that matches the visitor's GitHub theme through <picture>. To change a row,
edit profile.json and run:  python scripts/build_profile.py
"""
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
        for line in wrap(r["what"], 40, lists=False):
            y += 22
            g.append(f'<text x="0" y="{y}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(line)}</text>')
        g.append('</g>')
        parts.append("".join(g))
        y += 16
        if i < len(rows) - 1:
            parts.append(f'<rect x="0" y="{y}" width="{NW}" height="1" fill="{t["border"]}"/>')
    return _svg(max(y, 50), "ZagTrader systems: " + ", ".join(r["name"] for r in rows), "\n".join(parts), NW)


RENDERS = (("zag", render_zag), ("zag-narrow", render_zag_narrow))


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
