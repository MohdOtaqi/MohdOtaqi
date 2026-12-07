"""Render "Otaqi Street": every app in profile.json is a shop on a little Amman street.

  open shop (awning, OPEN sign)          = live
  "soon" note, flickering window         = in testing
  scaffolding, barrier, crane            = building

Light theme is the street by day, dark theme the same street at night. Desktop
gets one street (836 wide); phones get two terraced streets (420 wide) so the
shop signs stay readable. Pure SVG + CSS animation, so it plays inside GitHub's
<img> (no script, no foreignObject). Deterministic: the same profile.json gives
byte-identical files, so the daily Action only commits real changes.

    python scripts/build_street.py   ->  assets/street[-narrow]-{light,dark}.svg
"""
import os
import random

from build_profile import MONO, ROOT, SANS, counts, esc, load, wrap

ASSETS = os.path.join(ROOT, "assets")

PALETTES = {
    "light": dict(sky1="#8FD3EE", sky2="#FFE9C9", sun="#FFC94D", cloud="#FFFFFF",
                  hill1="#CFE6EA", hill2="#B4D3D9", house1="#EEF5F4", house2="#DDEBEA", hwin="#9DBFC6",
                  stone=["#F5ECDD", "#EFE2CB", "#F8F2E7", "#EADBC2"], edge="#C9B596", win="#86B5C7",
                  winlit="#86B5C7", door="#7A5A44", sign="#FFFDF7", signtext="#2B2B2B", walk="#E2DACB",
                  curb="#C9BFAE", road="#5E6876", dash="#F4F1EA", text="#1F2328", muted="#4E5A66",
                  teal="#0E9AA7", coral="#F07F5E", mustard="#F2B544", cat="#3B3B46", tank="#2E3440",
                  pole="#8A6E4B", lamp="#6B7280", strip="#EFE7DA", chalk="#5B6470", wall="#DCCAA8",
                  wallline="#C9B48E", legendgold="#B7791F", flower="#D9468F", leaf="#5E9C5A"),
    "dark": dict(sky1="#0B1433", sky2="#3A2D5C", sun="#FFF1BF", cloud="#5A5680",
                 hill1="#1B2648", hill2="#243259", house1="#2A3866", house2="#24315A", hwin="#FFD27A",
                 stone=["#3D4263", "#454A6E", "#393E5E", "#4A4F74"], edge="#2A2E48", win="#2B3152",
                 winlit="#FFD27A", door="#2A2238", sign="#1E2340", signtext="#FFE7A8", walk="#2C3250",
                 curb="#232842", road="#1B2032", dash="#4A5272", text="#F0F6FC", muted="#B8C0D8",
                 teal="#2FD3E0", coral="#FF9A7A", mustard="#FFC857", cat="#12121C", tank="#151A2B",
                 pole="#5B4A38", lamp="#9AA3B8", strip="#1E2238", chalk="#C9D1E6", wall="#2A2F50",
                 wallline="#22264A", legendgold="#FFC857", flower="#B0488A", leaf="#2F5A3E"),
}

WIDE = dict(W=836, H=480, name_size=40, name_y=62, tag_size=15.5, tag_wrap=90, tag_y=90, sun=(736, 78, 1.0),
            hill_dy=0, widths={"live": 82, "testing": 70, "building": 64}, gap=6,
            rows=[dict(keys=("live", "testing", "building"), gy=366,
                       heights=[150, 132, 118, 146, 124, 160, 128, 152, 116, 140, 170], lamps=(1, 5, 9))],
            mast=70, drop=44, bird_dy=0, taxi_s=12, scoot_s=9, walk=18, road=62)
NARROW = dict(W=420, H=580, name_size=30, name_y=46, tag_size=13.5, tag_wrap=44, tag_y=70, sun=(372, 52, .62),
              hill_dy=-76, widths={"live": 64, "testing": 56, "building": 64}, gap=5,
              rows=[dict(keys=("live", "testing"), gy=290, heights=[134, 118, 110, 130, 114, 140], lamps=(1, 3)),
                    dict(keys=("building",), gy=480, heights=[104, 92, 96, 96, 100], lamps=(0, 3))],
              mast=34, drop=26, bird_dy=-20, taxi_s=7, scoot_s=6, walk=12, road=44)



def css(W):
    return f"""
.pop{{transform-box:fill-box;transform-origin:50% 100%;animation:pop 1s cubic-bezier(.34,1.56,.64,1) both}}
@keyframes pop{{from{{opacity:0;transform:translateY(26px) scaleY(.55)}}to{{opacity:1;transform:none}}}}
.fade{{animation:fade 1s ease-out both}}@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
.drift{{animation:drift 70s linear infinite}}@keyframes drift{{from{{transform:translateX(-260px)}}to{{transform:translateX({W + 140}px)}}}}
.rays{{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.glow{{animation:glow 3.2s ease-in-out infinite}}@keyframes glow{{50%{{opacity:.55}}}}
.tw{{animation:tw 2.6s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.15}}}}
.birds{{animation:birds 24s linear infinite}}@keyframes birds{{from{{transform:translate(-120px,0)}}to{{transform:translate({W + 140}px,-40px)}}}}
.flap{{transform-box:fill-box;transform-origin:center;animation:flap .45s ease-in-out infinite alternate}}
@keyframes flap{{to{{transform:scaleY(-.6)}}}}
.taxi{{animation:taxi var(--t) linear infinite}}@keyframes taxi{{from{{transform:translateX(-140px)}}to{{transform:translateX({W + 150}px)}}}}
.scoot{{animation:scoot var(--t) linear infinite 2s}}@keyframes scoot{{from{{transform:translateX({W + 150}px)}}to{{transform:translateX(-120px)}}}}
.bob{{animation:bob .38s ease-in-out infinite alternate}}@keyframes bob{{to{{transform:translateY(-1.2px)}}}}
.wheel{{transform-box:fill-box;transform-origin:center;animation:spin .5s linear infinite}}
.wheelr{{transform-box:fill-box;transform-origin:center;animation:spin .5s linear infinite reverse}}
.crane{{transform-box:view-box;animation:crane 5s ease-in-out infinite alternate}}
@keyframes crane{{from{{transform:rotate(-5deg)}}to{{transform:rotate(4deg)}}}}
.hook{{animation:hook 2.5s ease-in-out infinite alternate}}@keyframes hook{{to{{transform:translateY(10px)}}}}
.tail{{transform-box:fill-box;transform-origin:0% 100%;animation:tail 1.6s ease-in-out infinite alternate}}
@keyframes tail{{from{{transform:rotate(-18deg)}}to{{transform:rotate(22deg)}}}}
.blink{{animation:blink 4s steps(1) infinite}}@keyframes blink{{0%,92%{{opacity:1}}93%,97%{{opacity:0}}}}
.flick{{animation:flick 3.4s steps(1) infinite}}@keyframes flick{{0%,40%,44%,70%{{opacity:1}}42%,72%,74%{{opacity:.25}}}}
.neon{{animation:neon 2.2s ease-in-out infinite}}@keyframes neon{{50%{{opacity:.45}}}}
.awn{{transform-box:fill-box;transform-origin:50% 0%;animation:awn 3s ease-in-out infinite alternate}}
@keyframes awn{{to{{transform:scaleY(1.08)}}}}
.sway{{transform-box:fill-box;transform-origin:50% 0%;animation:sway 4s ease-in-out infinite alternate}}
@keyframes sway{{from{{transform:rotate(-3deg)}}to{{transform:rotate(3deg)}}}}
.star{{animation:star 9s linear infinite 3s}}@keyframes star{{0%,88%{{opacity:0;transform:translate(0,0)}}90%{{opacity:1}}100%{{opacity:0;transform:translate(-160px,70px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def shops(data):
    """(sign text, lane key) per shop. A grouped games line becomes one shop, "5 games"."""
    out = []
    for lane in data["lanes"]:
        for it in lane["items"]:
            out.append((f'{it["count"]} games' if "count" in it else it["name"], lane["key"]))
    return out


def sign(x, w, y, name, size, fill, extra=""):
    """A shop sign; the font shrinks so a long name (n0tmot.com) fits the board."""
    fs = min(size, (w - 12) / (0.6 * max(len(name), 1)))
    return (f'<text x="{x + w / 2:.1f}" y="{y + 7.5 + fs * .36:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="{fs:.1f}" font-weight="800" fill="{fill}"{extra}>{esc(name)}</text>')


def building(i, x, w, h, gy, name, key, c, night, rnd, roof, delay):
    top = gy - h
    g = [f'<g class="pop" style="animation-delay:{delay:.2f}s">',
         f'<rect x="{x:.1f}" y="{top}" width="{w}" height="{h}" fill="{c["stone"][i % 4]}" stroke="{c["edge"]}" stroke-width="1"/>',
         f'<rect x="{x - 2:.1f}" y="{top - 4}" width="{w + 4}" height="5" rx="1.5" fill="{c["edge"]}"/>']
    if roof and i % 3 != 2:  # water tank on legs
        tx = x + 8 + (i % 2) * (w - 34)
        g.append(f'<rect x="{tx:.1f}" y="{top - 16}" width="18" height="12" rx="3" fill="{c["tank"]}"/>'
                 f'<rect x="{tx + 2:.1f}" y="{top - 4}" width="2" height="4" fill="{c["tank"]}"/>'
                 f'<rect x="{tx + 14:.1f}" y="{top - 4}" width="2" height="4" fill="{c["tank"]}"/>')
    if roof and i % 2 == 0:  # satellite dish
        dx = x + w - 14 if i % 4 == 0 else x + 12
        g.append(f'<path d="M{dx - 7:.1f} {top - 6} a7 7 0 0 0 14 0 z" fill="{c["lamp"]}" transform="rotate(-25 {dx:.1f} {top - 6})"/>'
                 f'<rect x="{dx - .8:.1f}" y="{top - 6}" width="1.6" height="6" fill="{c["lamp"]}"/>')
    cols = max(2, int((w - 12) // 18))
    gapx = (w - cols * 10) / (cols + 1)
    wy = top + 14
    while wy + 16 < gy - 66:
        for ci in range(cols):
            wx = x + gapx + ci * (10 + gapx)
            lit = night and rnd.random() < .62
            cls = ' class="glow"' if lit and rnd.random() < .3 else ""
            g.append(f'<rect x="{wx:.1f}" y="{wy:.0f}" width="10" height="15" rx="5" fill="{c["winlit"] if lit else c["win"]}"{cls}/>'
                     f'<rect x="{wx - 1:.1f}" y="{wy + 15:.0f}" width="12" height="2" fill="{c["edge"]}"/>')
        wy += 26
    sy = gy - 64
    if key == "building":
        g.append(f'<rect x="{x + 6:.1f}" y="{gy - 44}" width="{w - 12}" height="44" fill="{c["teal"]}" opacity=".22"/>')
        for k in range(3):
            g.append(f'<rect x="{x + 1 + k * (w - 4) / 2:.1f}" y="{top + 6}" width="2" height="{h - 6}" fill="{c["pole"]}"/>')
        yy = top + 18
        while yy < gy - 20:
            g.append(f'<rect x="{x:.1f}" y="{yy:.0f}" width="{w}" height="2" fill="{c["pole"]}"/>'
                     f'<line x1="{x + 2:.1f}" y1="{yy:.0f}" x2="{x + w / 2:.1f}" y2="{yy + 22:.0f}" stroke="{c["pole"]}" stroke-width="1.2"/>')
            yy += 22
        by = gy - 12
        stripes = "".join(f'<path d="M{x + 6 + k * 9:.1f} {by + 8} l4 -8 h4 l-4 8 z" fill="#1F2328"/>' for k in range(int((w - 14) // 9)))
        g.append(f'<rect x="{x + 4:.1f}" y="{by}" width="{w - 8}" height="8" fill="{c["mustard"]}"/>{stripes}'
                 f'<rect x="{x + 6:.1f}" y="{by + 8}" width="2" height="4" fill="{c["lamp"]}"/>'
                 f'<rect x="{x + w - 8:.1f}" y="{by + 8}" width="2" height="4" fill="{c["lamp"]}"/>')
        g.append(f'<rect x="{x + 4:.1f}" y="{sy}" width="{w - 8}" height="15" rx="2" fill="{c["sign"]}" stroke="{c["edge"]}"/>'
                 + sign(x, w, sy, name, 9.5, c["signtext"]))
    else:
        col = c["teal"] if key == "live" else c["coral"]
        neon = ' class="neon"' if night and key == "live" else ""
        g.append(f'<rect x="{x + 4:.1f}" y="{sy}" width="{w - 8}" height="15" rx="2" fill="{c["sign"]}" stroke="{c["edge"]}"/>'
                 + sign(x, w, sy, name, 10, col if night else c["signtext"], neon))
        n = int(w // 8)
        sw = w / n
        stripes = "".join(f'<rect x="{x + k * sw:.1f}" y="{gy - 48}" width="{sw:.1f}" height="11" fill="{col if k % 2 == 0 else "#FFFFFF"}"/>' for k in range(n))
        scal = "".join(f'<circle cx="{x + (k + .5) * sw:.1f}" cy="{gy - 37}" r="{sw / 2:.1f}" fill="{col if k % 2 == 0 else "#FFFFFF"}"/>' for k in range(n))
        g.append(f'<g class="awn">{stripes}{scal}</g>')
        ww = w - 30
        flick = ' class="flick"' if key == "testing" else ""
        g.append(f'<rect x="{x + 5:.1f}" y="{gy - 30}" width="{ww}" height="24" rx="2" fill="{"#FFE3A0" if night else c["win"]}" stroke="{c["edge"]}"{flick}/>'
                 f'<rect x="{x + w - 21:.1f}" y="{gy - 32}" width="15" height="32" rx="7" fill="{c["door"]}"/>'
                 f'<circle cx="{x + w - 9:.1f}" cy="{gy - 15}" r="1.2" fill="{c["mustard"]}"/>')
        if key == "live":
            g.append(f'<text x="{x + 5 + ww / 2:.1f}" y="{gy - 14}" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="700" '
                     f'fill="{c["coral"] if night else "#C2410C"}" class="neon">OPEN</text>'
                     f'<rect x="{x - 3:.1f}" y="{gy - 10}" width="7" height="10" rx="2" fill="#C66B3D"/>'
                     f'<circle cx="{x + .5:.1f}" cy="{gy - 14}" r="5" fill="#4F9D69"/>')
        else:
            rot = f'rotate(-6 {x + 21:.1f} {gy - 20})'
            g.append(f'<rect x="{x + 9:.1f}" y="{gy - 26}" width="24" height="12" fill="#FFFDF2" transform="{rot}"/>'
                     f'<text x="{x + 21:.1f}" y="{gy - 17}" text-anchor="middle" font-family="{SANS}" font-size="7.5" font-weight="700" fill="#B4532A" transform="{rot}">soon</text>'
                     f'<rect x="{x + w - 6:.1f}" y="{gy - 9}" width="9" height="9" fill="#C9A26B" stroke="#8C6B3F" stroke-width=".8"/>')
    g.append('</g>')
    return "".join(g)


def crane(cx, gy, h, mast, drop, c, delay):
    top = gy - h - mast
    rungs = "".join(f'<line x1="{cx - 2:.1f}" y1="{top + k * 10}" x2="{cx + 2:.1f}" y2="{top + 10 + k * 10}" stroke="#1F2328" stroke-width=".8"/>'
                    for k in range(mast // 10))
    return (f'<g class="pop" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{cx - 2:.1f}" y="{top}" width="4" height="{mast}" fill="{c["mustard"]}"/>{rungs}'
            f'<g class="crane" style="transform-origin:{cx:.1f}px {top}px">'
            f'<rect x="{cx - 96:.1f}" y="{top - 2}" width="124" height="4" fill="{c["mustard"]}"/>'
            f'<rect x="{cx + 14:.1f}" y="{top - 6}" width="13" height="11" fill="{c["tank"]}"/>'
            f'<rect x="{cx - 6:.1f}" y="{top - 12}" width="12" height="10" rx="2" fill="{c["mustard"]}"/>'
            f'<g class="hook"><line x1="{cx - 74:.1f}" y1="{top + 2}" x2="{cx - 74:.1f}" y2="{top + drop}" stroke="{c["tank"]}" stroke-width="1"/>'
            f'<rect x="{cx - 82:.1f}" y="{top + drop}" width="16" height="11" rx="1.5" fill="{c["coral"]}"/></g></g></g>')


def cat(x, y, c, night):
    eyes = ('<circle cx="-8" cy="-15.5" r="1.1" fill="#FFE27A"/><circle cx="-4.5" cy="-15.5" r="1.1" fill="#FFE27A"/>' if night else
            '<rect x="-9" y="-16" width="2" height="1" fill="#FFFFFF"/><rect x="-5.5" y="-16" width="2" height="1" fill="#FFFFFF"/>')
    return (f'<g class="fade" style="animation-delay:1.6s"><g transform="translate({x:.0f} {y})">'
            f'<path class="tail" d="M9 -4 q12 -2 10 -16" fill="none" stroke="{c["cat"]}" stroke-width="3" stroke-linecap="round"/>'
            f'<ellipse cx="2" cy="-7" rx="9" ry="7" fill="{c["cat"]}"/><circle cx="-6" cy="-15" r="5.5" fill="{c["cat"]}"/>'
            f'<path d="M-10 -18 l1 -6 l3 4 z M-5 -19 l2 -5 l2 5 z" fill="{c["cat"]}"/><g class="blink">{eyes}</g></g></g>')


def lamp(x, gy, c, night):
    out = (f'<rect x="{x - 1.2:.1f}" y="{gy - 70}" width="2.4" height="70" fill="{c["lamp"]}"/>'
           f'<path d="M{x - 1:.1f} {gy - 70} q0 -8 10 -8" fill="none" stroke="{c["lamp"]}" stroke-width="2.2"/>'
           f'<rect x="{x + 6:.1f}" y="{gy - 80}" width="8" height="5" rx="2" fill="{"#FFE6A3" if night else c["lamp"]}"/>')
    if night:
        out += f'<ellipse cx="{x + 10:.1f}" cy="{gy - 62}" rx="36" ry="46" fill="url(#lampglow)" class="glow"/>'
    return out


def road(W, gy, walk, road_h, c):
    y0 = gy + walk
    out = [f'<rect x="0" y="{gy}" width="{W}" height="{walk}" fill="{c["walk"]}"/>'
           f'<rect x="0" y="{y0 - 3}" width="{W}" height="3" fill="{c["curb"]}"/>'
           f'<rect x="0" y="{y0}" width="{W}" height="{road_h}" fill="{c["road"]}"/>']
    for k in range(0, W, 46):
        out.append(f'<rect x="{k + 8}" y="{y0 + road_h / 2 - 1.5:.0f}" width="24" height="3" rx="1.5" fill="{c["dash"]}" opacity=".8"/>')
    return "".join(out)


def wheel(x, y, r, cls):
    return (f'<g transform="translate({x} {y})"><g class="{cls}"><circle r="{r}" fill="#1F2328"/><circle r="2" fill="#9CA3AF"/>'
            f'<rect x="-.7" y="{-r + .5}" width="1.4" height="{2 * r - 1}" fill="#9CA3AF"/></g></g>')


def taxi(y, secs, night):
    beam = '<path d="M60 -12 l40 -8 l0 18 z" fill="#FFE6A3" opacity=".35"/>' if night else ""
    return (f'<g class="taxi" style="--t:{secs}s"><g transform="translate(0 {y})"><g class="bob">{beam}'
            f'<rect x="0" y="-14" width="62" height="16" rx="5" fill="#F6C33B"/><path d="M12 -14 l6 -10 h22 l8 10 z" fill="#F6C33B"/>'
            f'<path d="M16 -14 l4 -7 h8 v7 z M31 -14 v-7 h8 l5 7 z" fill="{"#FFE3A0" if night else "#BFE3F0"}"/>'
            f'<rect x="24" y="-29" width="14" height="5" rx="1.5" fill="#1F2328"/>'
            f'<text x="31" y="-25.2" text-anchor="middle" font-family="{MONO}" font-size="3.8" font-weight="700" fill="#F6C33B">TAXI</text>'
            f'<rect x="0" y="-6" width="62" height="2" fill="#1F2328" opacity=".25"/><rect x="58" y="-11" width="4" height="3" rx="1" fill="#FFF3C4"/></g>'
            f'{wheel(14, 2, 6, "wheel")}{wheel(48, 2, 6, "wheel")}</g></g>')


def scooter(y, secs, c):
    return (f'<g class="scoot" style="--t:{secs}s"><g transform="translate(0 {y})"><g class="bob">'
            f'<rect x="26" y="-30" width="15" height="13" rx="2.5" fill="{c["coral"]}"/><rect x="26" y="-25" width="15" height="2.5" fill="#FFFFFF"/>'
            f'<path d="M3 -4 C3 -14 10 -15 14 -12 L24 -12 C32 -12 36 -9 36 -4 Z" fill="#E9EEF2" stroke="#2F3542" stroke-width="1.2"/>'
            f'<path d="M5 -10 L2 -27 M-1 -27 h6" fill="none" stroke="#2F3542" stroke-width="2.2" stroke-linecap="round"/>'
            f'<path d="M20 -13 C18 -20 17 -24 15 -27" fill="none" stroke="#3D5A80" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M15 -26 L5 -24" fill="none" stroke="#3D5A80" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M20 -13 L13 -12 L11 -6" fill="none" stroke="#2F3542" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="14" cy="-32" r="5.2" fill="{c["coral"]}"/><rect x="8.6" y="-33" width="6" height="3" rx="1" fill="#2F3542"/></g>'
            f'{wheel(5, -3, 5, "wheelr")}{wheel(32, -3, 5, "wheelr")}</g></g>')


def sky(L, c, night, rnd):
    W, H = L["W"], L["H"]
    out = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    sx, sy, s = L["sun"]
    if night:
        for _ in range(int(46 * W / 836) + 6):
            x, y, r = rnd.uniform(10, W - 10), rnd.uniform(8, 230 + L["hill_dy"]), rnd.choice([.7, .9, 1.1, 1.4])
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#FFFFFF" class="tw" '
                       f'style="animation-delay:{rnd.uniform(0, 3):.2f}s;animation-duration:{rnd.uniform(2, 4.5):.1f}s"/>')
        out.append(f'<g class="star"><line x1="{sx - 36}" y1="{sy - 38}" x2="{sx - 6}" y2="{sy - 50}" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/></g>')
        out.append(f'<g transform="translate({sx} {sy}) scale({s})"><circle r="70" fill="url(#sunglow)" class="glow"/>'
                   f'<circle r="28" fill="{c["sun"]}"/><circle cx="12" cy="-8" r="24" fill="{c["sky1"]}" opacity=".92"/></g>')
    else:
        rays = "".join(f'<rect x="-1.5" y="-56" width="3" height="14" rx="1.5" fill="{c["sun"]}" transform="rotate({i * 30})"/>' for i in range(12))
        out.append(f'<g transform="translate({sx} {sy}) scale({s})"><circle r="80" fill="url(#sunglow)" class="glow"/>'
                   f'<g class="rays">{rays}</g><circle r="30" fill="{c["sun"]}"/></g>')
    for y, sc, delay, op in ((120, 1.1, 10, .9), (70, .8, 42, .8), (160, .6, 58, .7)):
        out.append(f'<g class="drift" style="animation-delay:-{delay}s"><g transform="translate(0 {y + L["hill_dy"] * .5:.0f}) scale({sc})" '
                   f'opacity="{op * (.38 if night else 1):.2f}"><ellipse rx="34" ry="14" fill="{c["cloud"]}"/>'
                   f'<circle cx="-12" cy="-8" r="14" fill="{c["cloud"]}"/><circle cx="10" cy="-12" r="17" fill="{c["cloud"]}"/></g></g>')
    if not night:
        birds = "".join(f'<g transform="translate({dx} {dy + L["bird_dy"]})"><path class="flap" style="animation-delay:{i * .12:.2f}s" '
                        f'd="M-6 0 q3 -4 6 0 q3 -4 6 0" fill="none" stroke="#3B4655" stroke-width="1.6" stroke-linecap="round"/></g>'
                        for i, (dx, dy) in enumerate([(0, 150), (16, 142), (30, 154), (-14, 160)]))
        out.append(f'<g class="birds">{birds}</g>')
    return "".join(out)


def hills(L, c, night, rnd):
    """Two hill bands of little Amman houses, with a dome and minaret, behind the first row."""
    W, dy, gy = L["W"], L["hill_dy"], L["rows"][0]["gy"]
    sx = W / 836
    out = [f'<g transform="translate(0 {dy}) scale({sx:.4f} 1)"><path d="M0 300 C120 250 220 262 330 282 C440 300 520 248 640 256 '
           f'C730 262 790 280 836 272 L836 {gy - dy} L0 {gy - dy} Z" fill="{c["hill1"]}"/></g>']
    for i in range(int(70 * sx)):
        x = rnd.uniform(0, W)
        base = 300 + dy - 30 * (1 - abs((x - W / 2) / (W / 2))) + rnd.uniform(-6, 6)
        w, h = rnd.choice([14, 18, 22]), rnd.choice([10, 13, 16])
        out.append(f'<rect x="{x:.0f}" y="{base - h + 14:.0f}" width="{w}" height="{h + 30}" fill="{c["house1"] if i % 2 else c["house2"]}"/>')
        if rnd.random() < .55:
            cls = ' class="tw"' if night else ""
            out.append(f'<rect x="{x + 4:.0f}" y="{base - h + 18:.0f}" width="3" height="3" fill="{c["hwin"]}"{cls} '
                       f'style="animation-delay:{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(3, 7):.1f}s"/>')
    mx = round(572 * sx)
    out.append(f'<g fill="{c["house2"]}" transform="translate({mx} {232 + dy})"><rect width="6" height="56"/><path d="M-2 2 l5 -10 l5 10 z"/>'
               f'<path d="M18 48 a22 22 0 0 1 44 0 z"/><rect x="16" y="48" width="48" height="20"/></g>')
    out.append(f'<g transform="translate(0 {dy}) scale({sx:.4f} 1)"><path d="M0 330 C150 300 260 318 380 326 C500 334 600 306 720 312 '
               f'C780 316 812 322 836 320 L836 {gy - dy} L0 {gy - dy} Z" fill="{c["hill2"]}"/></g>')
    return "".join(out)


def terrace(W, y0, y1, c):
    """Stone retaining wall between two streets, with bougainvillea hanging over it."""
    out = [f'<rect x="0" y="{y0}" width="{W}" height="{y1 - y0}" fill="{c["wall"]}"/>']
    for r, yy in enumerate(range(y0 + 10, y1, 12)):
        out.append(f'<rect x="0" y="{yy}" width="{W}" height="1.2" fill="{c["wallline"]}"/>')
        out.extend(f'<rect x="{xx + (r % 2) * 14}" y="{yy - 10.8:.1f}" width="1.2" height="10.8" fill="{c["wallline"]}"/>'
                   for xx in range(0, W, 28))
    out.append(f'<rect x="0" y="{y0}" width="{W}" height="5" fill="{c["curb"]}"/>')
    for k, bx in enumerate(range(18, W - 10, 74)):  # bougainvillea spilling over the wall top
        r = random.Random(bx)
        blobs = []
        for _ in range(16):
            dx, dy = r.uniform(-18, 18), r.uniform(0, 1) ** 1.6 * 44
            dx *= 1 - dy / 60
            col = c["leaf"] if r.random() < .3 else c["flower"]
            blobs.append(f'<circle cx="{bx + dx:.1f}" cy="{y0 + 4 + dy:.1f}" r="{r.uniform(3, 6.5):.1f}" fill="{col}"/>')
        out.append(f'<g class="sway" style="animation-delay:-{k * .7:.1f}s">{"".join(blobs)}</g>')
    return "".join(out)


def render_street(data, theme, narrow=False):
    L = NARROW if narrow else WIDE
    c, night = PALETTES[theme], theme == "dark"
    W, H = L["W"], L["H"]
    rnd = random.Random(11)
    items = shops(data)
    p = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sky1"]}"/>'
         f'<stop offset="1" stop-color="{c["sky2"]}"/></linearGradient>'
         f'<radialGradient id="sunglow"><stop offset="0" stop-color="{c["sun"]}" stop-opacity=".55"/><stop offset="1" stop-color="{c["sun"]}" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="lampglow"><stop offset="0" stop-color="#FFD27A" stop-opacity=".55"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         '<g clip-path="url(#frame)">', sky(L, c, night, rnd)]

    tag = "".join(f'<text x="{L["name_size"] * .78:.0f}" y="{L["tag_y"] + k * L["tag_size"] * 1.3:.0f}" font-family="{SANS}" '
                  f'font-size="{L["tag_size"]}" fill="{c["muted"]}">{esc(line)}</text>'
                  for k, line in enumerate(wrap(data["tagline"], L["tag_wrap"], lists=False)))
    p.append(f'<g class="fade"><text x="{L["name_size"] * .75:.0f}" y="{L["name_y"]}" font-family="{SANS}" font-size="{L["name_size"]}" '
             f'font-weight="800" letter-spacing="-1.2" fill="{c["text"]}">{esc(data["name"])}</text>{tag}</g>')
    p.append(hills(L, c, night, rnd))

    n = 0
    for ri, row in enumerate(L["rows"]):
        gy = row["gy"]
        if ri:  # the lower street sits in front of a terrace wall below the upper street's road
            p.append(terrace(W, L["rows"][ri - 1]["gy"] + L["walk"] + L["road"], gy, c))
        rshops = [s for s in items if s[1] in row["keys"]]
        total = sum(L["widths"][k] for _, k in rshops) + L["gap"] * (len(rshops) - 1)
        x = (W - total) / 2
        crane_i = len(rshops) - 3 if "building" in row["keys"] else -1
        later = []
        for i, (name, key) in enumerate(rshops):
            w, h = L["widths"][key], row["heights"][i % len(row["heights"])]
            cat_here = ri == 0 and i == 1
            p.append(building(i, x, w, h, gy, name, key, c, night, rnd, roof=i != crane_i and not cat_here, delay=.15 + n * .09))
            if cat_here:
                later.append(cat(x + w * .63, gy - h - 4, c, night))
            if i == crane_i:
                later.append(crane(x + w / 2, gy, h, L["mast"], L["drop"], c, .45 + n * .09))
            if i in row["lamps"] and i < len(rshops) - 1:
                later.append(lamp(x + w + L["gap"] / 2, gy, c, night))
            x += w + L["gap"]
            n += 1
        p.extend(later)
        p.append(road(W, gy, L["walk"], L["road"], c))

    roads = [r["gy"] + L["walk"] for r in L["rows"]]
    p.append(taxi(roads[0] + 22, L["taxi_s"], night))
    p.append(scooter(roads[-1] + L["road"] - 8, L["scoot_s"], c))

    cnt = counts(data)
    y_strip = roads[-1] + L["road"]
    p.append(f'<rect x="0" y="{y_strip}" width="{W}" height="{H - y_strip}" fill="{c["strip"]}"/>')
    parts = [f'<tspan fill="{c["teal"]}" font-weight="700">{cnt.get("live", 0)} open</tspan> for business',
             f'<tspan fill="{c["coral"]}" font-weight="700">{cnt.get("testing", 0)} soft-opening</tspan> (in testing)',
             f'<tspan fill="{c["legendgold"]}" font-weight="700">{cnt.get("building", 0)} under construction</tspan>']
    lines = ["  ·  ".join(parts)] if not narrow else ["  ·  ".join(parts[:2]), parts[2]]
    fs = 12 if not narrow else 11.5
    y0 = (y_strip + H) / 2 - (len(lines) - 1) * fs * .7 + fs * .35
    for k, line in enumerate(lines):
        p.append(f'<text x="{W / 2}" y="{y0 + k * fs * 1.45:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{fs}" '
                 f'letter-spacing=".4" fill="{c["chalk"]}">{line}</text>')
    p.append('</g>')

    names = lambda key: ", ".join(nm for nm, k in items if k == key)  # noqa: E731
    label = (f'{data["name"]}: {data["tagline"]}. A street of my apps. Open (live): {names("live")}. '
             f'Soft-opening (in testing): {names("testing")}. Under construction: {names("building")}.')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{esc(label)}">\n<title>{esc(label)}</title>\n<style>{css(W)}</style>\n' + "\n".join(p) + "\n</svg>\n")


def main():
    data = load(os.path.join(ROOT, "profile.json"))
    os.makedirs(ASSETS, exist_ok=True)
    for theme in PALETTES:
        for suffix, narrow in (("", False), ("-narrow", True)):
            path = os.path.join(ASSETS, f"street{suffix}-{theme}.svg")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(render_street(data, theme, narrow))
            print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
