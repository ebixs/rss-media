"""Scenes for «توضیح کامل» ep.3: what an automatic upper-arm blood-pressure monitor does, cuff to numbers.
Flat vector, real device colours. Called by scripts/reel_explain.py."""

SKIN, SKIN_D = "#E2AE8C", "#C98F6C"
CUFF, CUFF_D, CUFF_L = "#4A5A68", "#34414C", "#6C7D8B"
AIR, AIR_D = "#CFE9F7", "#6FB1D6"
BODY, EDGE = "#F4F6F8", "#A9B5BF"
LCD, INK = "#D3DECF", "#1B2430"
BLOOD, BLOOD_D = "#C7303A", "#8E1A22"
BAD = "#B42318"
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def an(name, dur, delay, it="1", ease="ease", fill="both"):
    return f"animation: {name} {dur:.3f}s {ease} {delay:.3f}s {it} {fill};"


def lab(text, x, y, t, cls="", dur=0.5, until=None):
    inner = (f'<div style="position:absolute; left:{x}px; top:{y}px; transform:translateX(-50%);">'
             f'<p class="lab {cls}" style="position:relative; {an("pop", dur, t)}">{text}</p></div>')
    return inner if until is None else f'<div style="{an("fadeout", .3, until)}">{inner}</div>'


def show(inner, t0, t1=None, d=.35):
    """Fade an SVG group in at t0 (None = from the start) and out at t1."""
    if t1 is not None:
        inner = f'<g style="{an("fadeout", d, t1)}">{inner}</g>'
    return inner if t0 is None else f'<g style="{an("fadein", d, t0)}">{inner}</g>'


def txt(s, x, y, size, color=INK, w=900, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}" fill="{color}" direction="ltr">{s}</text>'


def ticker(vals, x, y, size, t0, t1, color=INK):
    """Numbers replaced one after another between t0 and t1; the last one stays."""
    st, out = (t1 - t0) / len(vals), []
    for k, v in enumerate(vals):
        a = t0 + k * st
        out.append(show(txt(v, x, y, size, color), a, a + st if k < len(vals) - 1 else None, .02))
    return "".join(out)


def monitor(x, y, s, inner):
    """Tabletop monitor, 460x400 at s=1, (x, y) = top left. `inner` is drawn on the LCD (340x260 at 60,44)."""
    return f"""<g transform="translate({x} {y}) scale({s})">
  <ellipse cx="230" cy="404" rx="230" ry="16" fill="rgba(27,36,48,.12)"/>
  <rect x="0" y="0" width="460" height="400" rx="46" fill="{BODY}" stroke="{EDGE}" stroke-width="5"/>
  <rect x="44" y="36" width="372" height="262" rx="20" fill="{LCD}" stroke="#8C9A8A" stroke-width="5"/>
  {inner}
  <rect x="150" y="322" width="160" height="50" rx="25" fill="#2F7FB8"/>
  <circle cx="230" cy="347" r="11" fill="none" stroke="#fff" stroke-width="5"/>
</g>"""


def hose(d):
    return (f'<path d="{d}" fill="none" stroke="{CUFF_D}" stroke-width="24" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{CUFF_L}" stroke-width="12" stroke-linecap="round"/>')


def arm():
    """Bare arm lying left (shoulder) to right (hand), 1080 wide, around y=0..250."""
    return f"""<path d="M-40 0 Q200 -22 430 10 Q560 28 640 22 Q800 10 900 40 L960 34 Q1010 14 1040 34 Q1052 50 1020 62
      L1050 70 Q1072 84 1054 100 Q1070 112 1052 128 Q1064 142 1040 152 Q980 172 900 160 Q760 196 620 214 Q520 246 400 244 Q180 262 -40 250 Z" fill="{SKIN}"/>
  <path d="M612 50 Q630 110 606 176" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round" opacity=".7"/>
  <path d="M-40 -14 L70 -20 Q86 120 70 270 L-40 268 Z" fill="#8FB0C9"/>
  <path d="M52 -18 Q70 120 52 268" fill="none" stroke="#6F93AF" stroke-width="7"/>"""


def heart(x, y, s, style=""):
    return f"""<g transform="translate({x} {y}) scale({s})"><g style="transform-box: fill-box; transform-origin: center; {style}">
  <path d="M0 70 C-100 0 -84 -78 -36 -78 C-12 -78 0 -58 0 -48 C0 -58 12 -78 36 -78 C84 -78 100 0 0 70 Z" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="6"/>
  <path d="M-48 -40 Q-58 -20 -44 4" fill="none" stroke="#F0A0A4" stroke-width="9" stroke-linecap="round"/></g></g>"""


# ---------- the artery under the cuff: layers whose lower edge is pushed down by `p` px ----------
def edge_path(y, p):
    q = y + p
    return f"M-10 300 L1090 300 L1090 {y} L900 {y} C820 {y} 800 {q} 720 {q} L360 {q} C280 {q} 260 {y} 180 {y} L-10 {y} Z"


def layer(name, y, k, fill, keys, dur, t0, stroke="none", sw=0):
    """One tissue layer; keys = [(time, push)]. Returns (css, svg)."""
    fr = "".join(f'{max(0, min(100, (t - t0) / dur * 100)):.2f}% {{ d: path("{edge_path(y, round(p * k, 1))}"); }}' for t, p in keys)
    return (f"@keyframes {name} {{ {fr} }}",
            f'<path d="{edge_path(y, 0)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" style="{an(name, dur, t0, ease="linear")}"/>')


def cells(t0, t1, speed, n, seed=0):
    return "".join(
        f'<g style="{an("flow", speed, t0 - k * speed / n, "infinite", "linear")}"><ellipse cx="-60" cy="{842 + (k * 53 + seed) % 136}" rx="34" ry="20" '
        f'fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="3"/></g>' for k in range(n))


def person(T):
    """Older man seated side-on at a table; the arm hangs first, then rests on the table."""
    L = T["L"]
    t8, t9 = L[8], L[9][0]
    cuff_h = f'<rect x="-52" y="60" width="104" height="120" rx="20" fill="{CUFF}" stroke="{CUFF_D}" stroke-width="5"/>'
    hang = f"""<g transform="translate(470 690)">
      <path d="M-46 0 Q-50 200 -34 400 L-30 452 Q0 486 28 452 L34 400 Q52 200 46 0 Z" fill="{SKIN}"/>
      <path d="M-56 -30 Q0 -62 56 -30 L50 56 L-50 56 Z" fill="#7FA3BE"/>{cuff_h}</g>"""
    rest = f"""<g transform="translate(470 690)">
      <path d="M-44 10 Q-30 150 60 214 L330 232 Q400 236 420 214 Q424 188 380 180 L330 168 L120 136 Q60 90 46 0 Z" fill="{SKIN}"/>
      <path d="M-56 -30 Q0 -62 56 -30 L62 44 L-46 58 Z" fill="#7FA3BE"/>
      <g transform="rotate(-24 0 110)"><rect x="-46" y="58" width="104" height="104" rx="20" fill="{CUFF}" stroke="{CUFF_D}" stroke-width="5"/></g></g>"""
    up = "".join(f'<path d="M0 {k * 46} L34 {k * 46 - 32} L68 {k * 46}" fill="none" stroke="{BAD}" stroke-width="14" stroke-linecap="round" '
                 f'stroke-linejoin="round" style="{an("blink", 1.0, t8[0] + 1.2 - k * .2, "infinite", "linear")}"/>' for k in range(3))
    return f"""
  <rect x="-10" y="1290" width="1100" height="200" fill="#E7DDD0"/>
  <rect x="170" y="560" width="90" height="640" rx="40" fill="#B98F6A"/>
  <rect x="180" y="1030" width="420" height="80" rx="34" fill="#C9A07A"/>
  <rect x="200" y="1100" width="34" height="200" fill="#8F6A4A"/><rect x="540" y="1100" width="34" height="200" fill="#8F6A4A"/>
  <path d="M330 960 L640 960 Q700 964 700 1030 L690 1270 L600 1270 L596 1080 L330 1080 Z" fill="#4B5F73"/>
  <path d="M596 1262 L694 1262 Q770 1276 770 1306 L596 1306 Z" fill="#3A3F46"/>
  <path d="M300 660 Q310 590 400 580 L500 584 Q570 600 576 700 L580 1040 L290 1040 Z" fill="#94B7D0"/>
  <rect x="412" y="500" width="80" height="100" rx="30" fill="{SKIN_D}"/>
  <g style="transform-origin: 450px 580px; {an("nod", 3.2, 0, "infinite", "ease-in-out")}">
    <path d="M370 400 Q370 300 460 300 Q552 304 556 400 L572 440 Q576 454 556 456 L552 500 Q546 548 486 546 Q400 540 378 470 Z" fill="{SKIN}"/>
    <path d="M362 440 Q340 280 460 272 Q548 272 560 340 Q500 330 440 350 Q430 400 410 404 Q400 440 396 470 Z" fill="#C9CDD1"/>
    <ellipse cx="424" cy="436" rx="18" ry="28" fill="{SKIN_D}"/>
    <circle cx="522" cy="402" r="8" fill="{INK}"/><path d="M500 376 Q520 366 540 376" fill="none" stroke="#AEB4B9" stroke-width="8" stroke-linecap="round"/>
    <path d="M514 496 Q532 502 548 494" fill="none" stroke="#9A5B45" stroke-width="6" stroke-linecap="round"/>
  </g>
  <rect x="620" y="930" width="440" height="34" rx="14" fill="#A97C56"/><rect x="980" y="960" width="34" height="340" fill="#8F6A4A"/>
  <g style="transform-box: fill-box; transform-origin: center; {an("pulse", .9, 0, "infinite", "ease-in-out")}">{heart(378, 800, .42)}</g>
  {monitor(840, 740, .46, show(ticker(["128", "133", "138"], 230, 200, 130, t8[0] + .9, t8[1], BAD), None, t9) + show(txt("- - -", 230, 190, 110), t9 + .3))}
  {show(hang, None, t9, .4)}
  {show(f'<g transform="translate(910 600)">{up}</g>', t8[0] + 1.0, t9)}
  {show(rest + f'<line x1="300" y1="800" x2="1060" y2="800" stroke="#166534" stroke-width="7" stroke-dasharray="20 14" style="{an("dash", 1.2, t9, "infinite", "linear")}"/>', t9, None, .4)}
"""


def html(T):
    L, S = T["L"], T["scene"]
    css, out = [], []

    # ---------- 1. cuff and its air bladder ----------
    c0, c1 = S["cuff"]
    t1 = L[1][0]
    arrows = "".join(f'<circle r="11" cx="0" cy="0" fill="{AIR}" stroke="{AIR_D}" stroke-width="3" '
                     f'style="offset-path: path(\'M700 620 C660 800 520 760 440 900\'); {an("along", 1.3, t1 + .2 + k * .26, "infinite", "linear")}"/>' for k in range(5))
    out.append(f"""<section data-scene="cuff"><svg viewBox="0 0 1080 1920">
  <rect x="-10" y="1200" width="1100" height="300" fill="#E4D3BF"/><rect x="-10" y="1200" width="1100" height="16" fill="#CDB698"/>
  {monitor(540, 210, 1.0, ticker(["0", "32", "68", "104", "139", "160"], 230, 190, 150, c0 + .3, t1 + 1.6) + txt("mmHg", 230, 264, 44, "#55624F", 700))}
  {hose("M700 610 C660 800 520 760 440 900")}
  <g transform="translate(0 945)">{arm()}</g>
  <g style="transform-box: fill-box; transform-origin: center; {an("inflate", max(2.0, t1 + 1.6 - c0), c0 + .3, ease="ease-out")}">
    <rect x="190" y="900" width="350" height="330" rx="54" fill="{CUFF}" stroke="{CUFF_D}" stroke-width="7"/>
    <path d="M214 930 Q206 1065 214 1200 M516 930 Q524 1065 516 1200" fill="none" stroke="{CUFF_L}" stroke-width="6" stroke-dasharray="14 10"/>
    <rect x="404" y="884" width="72" height="34" rx="12" fill="{CUFF_D}"/>
    {show(f'<rect x="236" y="940" width="258" height="250" rx="60" fill="{AIR}" stroke="{AIR_D}" stroke-width="7" style="transform-box: fill-box; transform-origin: center; {an("breathe", 1.1, t1, "infinite", "ease-in-out")}"/>', t1 + .1)}
  </g>
  {show(arrows, t1 + .1)}
</svg>
{lab("بازوبند", 240, 780, c0 + .7, "dark")}
{lab("کیسهٔ هوا", 365, 1035, t1 + .6)}
{lab("روی بازوی لخت، کمی بالاتر از آرنج", 560, 1310, t1 + 1.2, "ok")}
</section>""")

    # ---------- 2. artery: shut, then let go ----------
    a0, a1 = S["artery"]
    t3, t4 = L[3][0], L[4][0]
    P = 180                                   # push that closes the 160 px lumen onto the bone side
    keys = [(a0, 20), (a0 + .5, 30), (a0 + 1.5, P), (t3 + .2, P), (t4, 118)]
    t, base = t4, 118
    while t + .8 < a1:                        # each heartbeat lifts the wall a little
        keys += [(t + .18, max(0, base - 62)), (t + .62, base)]
        base = max(44, base - 12)
        t += .8
    keys.append((a1 + .4, base))
    dur = a1 + .4 - a0
    parts = [layer("lMus", 830, 1.0, "#C9776C", keys, dur, a0, "#7E1219", 16), layer("lFat", 600, .9, "#F5DD9B", keys, dur, a0),
             layer("lSkin", 500, .88, "#E9AC8F", keys, dur, a0, "#D08E70", 6), layer("lAir", 410, .86, AIR, keys, dur, a0, AIR_D, 8)]
    css += [p[0] for p in parts]
    shut = a0 + 1.4
    out.append(f"""<section data-scene="artery"><svg viewBox="0 0 1080 1920">
  <rect x="-10" y="800" width="1100" height="220" fill="#A3202A"/>
  {show(cells(a0, shut, 2.4, 12), None, shut)}
  {show("".join(f'<g style="{an("jitter", .8, shut + k * .09, "infinite", "ease-in-out")}"><ellipse cx="{30 + (k * 61) % 190}" cy="{850 + (k * 47) % 130}" rx="34" ry="20" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="3"/></g>' for k in range(9)), shut, t4)}
  {show(cells(t4, a1, 2.6, 12, 31), t4)}
  <rect x="-10" y="1010" width="1100" height="16" fill="#7E1219"/>
  <rect x="-10" y="1026" width="1100" height="150" fill="#B9635A"/>
  <rect x="-10" y="1176" width="1100" height="190" fill="#F3EAD8" stroke="#D9C9A8" stroke-width="8"/>
  <rect x="-10" y="1226" width="1100" height="90" fill="#EBD9B4"/>
  {parts[0][1]}{parts[1][1]}{parts[2][1]}
  <path d="M150 100 L930 100 L930 440 L150 440 Z" fill="none"/>
  <clipPath id="cc"><rect x="170" y="90" width="740" height="700"/></clipPath>
  <g clip-path="url(#cc)">{parts[3][1]}</g>
  <rect x="-10" y="60" width="1100" height="352" fill="#F6F4F0" style="clip-path: polygon(0 0, 100% 0, 100% 100%, 84% 100%, 84% 0, 16% 0, 16% 100%, 0 100%);"/>
  <path d="M150 300 Q150 250 200 250 L880 250 Q930 250 930 300 L930 420 L908 420 L908 300 L172 300 L172 420 L150 420 Z" fill="{CUFF}"/>
  <rect x="0" y="60" width="1080" height="190" fill="#F6F4F0"/>
  {show("".join(f'<path d="M{360 + k * 180} 330 l0 60 m-26 -26 l26 26 l26 -26" fill="none" stroke="#2F7FB8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" style="{an("push", .9, a0 + k * .12, "infinite", "ease-in-out")}"/>' for k in range(3)), a0 + .3, t3)}
  {show("".join(f'<path d="M{360 + k * 180} 390 l0 -60 m-26 26 l26 -26 l26 26" fill="none" stroke="#2F7FB8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" style="{an("rise", 1.1, t3 + k * .15, "infinite", "ease-in-out")}"/>' for k in range(3)), t3)}
</svg>
{lab("رگ بازو", 130, 1050, a0 + .4, "dark")}
{lab("استخوان", 930, 1235, a0 + .7)}
{lab("رگ بسته شد", 540, 1060, shut + .2, "bad", until=t4 - .1)}
{lab("هوا کم می‌شه", 540, 170, t3 + .3, until=t4 + .2)}
{lab("خون برگشت", 540, 1060, t4 + .4, "ok")}
</section>""")

    # ---------- 3. sensor: the pulses in the cuff ----------
    s0, s1 = S["sensor"]
    import math
    pts, n = [], 300
    for i in range(n + 1):
        u = i / n
        pts.append(f"{60 + u * 860:.1f},{610 - (170 * math.exp(-((u - .5) / .23) ** 2) + 8) * math.sin(u * 2 * math.pi * 15):.1f}")
    d = s1 - s0
    out.append(f"""<section data-scene="sensor"><svg viewBox="0 0 1080 1920">
  <g transform="translate(50 0)">
  <rect x="0" y="330" width="980" height="560" rx="54" fill="{BODY}" stroke="{EDGE}" stroke-width="7"/>
  <rect x="36" y="368" width="908" height="484" rx="26" fill="{LCD}" stroke="#8C9A8A" stroke-width="6"/>
  <polyline points="{' '.join(pts)}" fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="round" pathLength="1000" stroke-dasharray="1000"
    style="{an("draw", d * .55, s0 + .2, ease="linear")}"/>
  {show(f'<line x1="330" y1="400" x2="330" y2="820" stroke="{BAD}" stroke-width="8" stroke-dasharray="16 12"/><line x1="608" y1="400" x2="608" y2="820" stroke="#1F5F93" stroke-width="8" stroke-dasharray="16 12"/>', s0 + d * .6)}
  </g>
  <g transform="translate(60 1130)">
    <rect x="300" y="-70" width="360" height="300" rx="50" fill="{CUFF}" stroke="{CUFF_D}" stroke-width="7" style="transform-box: fill-box; transform-origin: center; {an("thump", .8, s0, "infinite", "ease-out")}"/>
    {"".join(f'<path d="M{700 + k * 50} {-10 - k * 24} Q{760 + k * 60} 80 {700 + k * 50} {170 + k * 24}" fill="none" stroke="#2F7FB8" stroke-width="12" stroke-linecap="round" style="{an("blink", .8, s0 + k * .12, "infinite", "linear")}"/><path d="M{260 - k * 50} {-10 - k * 24} Q{200 - k * 60} 80 {260 - k * 50} {170 + k * 24}" fill="none" stroke="#2F7FB8" stroke-width="12" stroke-linecap="round" style="{an("blink", .8, s0 + k * .12, "infinite", "linear")}"/>' for k in range(2))}
  </g>
</svg>
{lab("تکون‌های رگ", 540, 220, s0 + .4, "dark")}
{lab("عدد بالا", 380, 910, s0 + d * .62, "bad")}
{lab("عدد پایین", 658, 910, s0 + d * .74)}
</section>""")

    # ---------- 4. the two numbers ----------
    n0, n1 = S["numbers"]
    t7 = L[7][0]
    out.append(f"""<section data-scene="numbers"><svg viewBox="0 0 1080 1920">
  {monitor(170, 190, 1.6, f'''
    <rect x="64" y="50" width="332" height="112" rx="14" fill="#F8DEDB" style="{an("fadein", .3, n0 + .5)}"/>
    <rect x="64" y="50" width="332" height="112" rx="14" fill="{LCD}" style="{an("fadein", .3, t7)}"/>
    <rect x="64" y="174" width="332" height="112" rx="14" fill="#D7E9F6" style="{an("fadein", .3, t7 + .2)}"/>''' + txt("118", 230, 146, 116) + txt("76", 230, 270, 116))}
  <rect x="-10" y="1200" width="1100" height="14" fill="#7E1219"/><rect x="-10" y="1214" width="1100" height="120" fill="#A3202A"/><rect x="-10" y="1334" width="1100" height="14" fill="#7E1219"/>
  {show("".join(f'<g style="{an("surge", .9, n0 + k * .05, "infinite", "ease-out")}"><ellipse cx="{-40 + k * 96}" cy="{1244 + (k * 37) % 62}" rx="30" ry="18" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="3"/></g>' for k in range(13)), None, t7)}
  {show("".join(f'<g style="{an("drift", 2.4, t7 + k * .05, "infinite", "linear")}"><ellipse cx="{-40 + k * 96}" cy="{1244 + (k * 37) % 62}" rx="30" ry="18" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="3"/></g>' for k in range(13)), t7)}
  {show(heart(540, 1035, 1.35, an("beat", .9, n0, "infinite", "ease-out")), None, t7)}
  {show(heart(540, 1035, 1.35, an("rest", 1.8, t7, "infinite", "ease-in-out")), t7)}
</svg>
{lab("قلب می‌زنه", 830, 990, n0 + .6, "bad", until=t7 - .1)}
{lab("قلب بین دو ضربان", 860, 990, t7 + .4)}
{lab("عددها نمونه‌ان", 540, 110, n0 + .5)}
</section>""")

    # ---------- 5. person: arm position, rest, silence ----------
    p0, p1 = S["person"]
    t8, t9, t10, t11 = (L[i][0] for i in (8, 9, 10, 11))
    tick = (t11 - t10 - .7) / 5
    ring = f"""<circle cx="850" cy="430" r="130" fill="#fff" stroke="#DCE3E9" stroke-width="20"/>
      <circle cx="850" cy="430" r="130" fill="none" stroke="#2F7FB8" stroke-width="20" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000"
        transform="rotate(-90 850 430)" style="{an("draw", tick * 5, t10 + .3, ease="linear")}"/>
      {ticker([str(k).translate(FA) for k in range(1, 6)], 850, 462, 120, t10 + .3, t10 + .3 + tick * 5)}"""
    talk = f"""<g style="{an("pop", .4, t11 + .2)} transform-box: fill-box; transform-origin: center;">
      <path d="M660 300 Q660 250 710 250 L960 250 Q1010 250 1010 300 L1010 430 Q1010 480 960 480 L740 480 L640 540 L672 470 Q660 455 660 430 Z" fill="#fff" stroke="{EDGE}" stroke-width="6"/>
      {"".join(f'<circle cx="{760 + k * 76}" cy="365" r="20" fill="#8C99A5" style="{an("blink", .9, t11 + k * .2, "infinite", "linear")}"/>' for k in range(3))}</g>
      <path d="M680 480 L990 252" stroke="{BAD}" stroke-width="20" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .4, t11 + 1.0, ease="ease-out")}"/>"""
    out.append(f"""<section data-scene="person"><svg viewBox="0 0 1080 1920">{person(T)}
  {show(ring, t10, t11)}
  {show(talk, t11)}
</svg>
{lab("دست آویزون", 250, 1130, t8 + .5, "bad", until=t9 - .1)}
{lab("بالاتر از واقعی", 880, 470, t8 + 1.4, "bad", until=t9 - .1)}
{lab("هم‌سطح قلب", 860, 620, t9 + .5, "ok")}
{lab("دقیقه استراحت", 850, 180, t10 + .4, until=t11 - .1)}
</section>""")

    # ---------- 6. measure twice ----------
    w0, w1 = S["twice"]
    out.append(f"""<section data-scene="twice"><svg viewBox="0 0 1080 1920">
  {monitor(60, 330, .92, txt("121", 230, 152, 112) + txt("78", 230, 274, 112))}
  <g style="{an("fadein", .4, w0 + 1.5)}">{monitor(600, 330, .92, txt("118", 230, 152, 112) + txt("76", 230, 274, 112))}</g>
  <circle cx="540" cy="1010" r="180" fill="#fff" stroke="#DCE3E9" stroke-width="24"/>
  <circle cx="540" cy="1010" r="180" fill="none" stroke="#2F7FB8" stroke-width="24" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" transform="rotate(-90 540 1010)"
    style="{an("draw", 1.5, w0 + .3, ease="linear")}"/>
  <line x1="540" y1="1010" x2="540" y2="880" stroke="{INK}" stroke-width="12" stroke-linecap="round" style="transform-origin: 540px 1010px; {an("spin", 1.5, w0 + .3, ease="linear")}"/>
  <circle cx="540" cy="1010" r="14" fill="{INK}"/>
</svg>
{lab("بار اول", 270, 230, w0 + .3, "dark")}
{lab("بار دوم", 810, 230, w0 + 1.6, "dark")}
{lab("۱ دقیقه فاصله", 540, 1240, w0 + .7)}
{lab("هر دو عدد رو یادداشت کنید", 540, 1345, w0 + 2.0, "ok")}
</section>""")

    # ---------- 7. dialysis fistula arm ----------
    f0, f1 = S["fistula"]
    out.append(f"""<section data-scene="fistula"><svg viewBox="0 0 1080 1920">
  <g transform="translate(0 700)">{arm()}
    <path d="M90 150 Q400 160 640 130 Q800 116 930 112" fill="none" stroke="{BLOOD}" stroke-width="20" stroke-linecap="round" opacity=".75"/>
    <path d="M90 84 Q380 70 620 92 Q740 44 800 78 Q850 110 890 114" fill="none" stroke="#5B78B8" stroke-width="32" stroke-linecap="round" opacity=".85"
      style="{an("glow", 1.0, f0, "infinite", "ease-in-out")}"/>
    <circle cx="892" cy="113" r="36" fill="none" stroke="{INK}" stroke-width="8" style="transform-box: fill-box; transform-origin: center; {an("pulse2", 1.0, f0 + .3, "infinite", "ease-in-out")}"/>
  </g>
  <g style="{an("dropin", .7, f0 + .5)}"><g opacity=".92"><rect x="190" y="665" width="330" height="320" rx="54" fill="{CUFF}" stroke="{CUFF_D}" stroke-width="7"/></g></g>
  <path d="M225 700 L485 950" stroke="{BAD}" stroke-width="34" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .3, f0 + 1.3)}"/>
  <path d="M485 700 L225 950" stroke="{BAD}" stroke-width="34" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .3, f0 + 1.55)}"/>
</svg>
{lab("فیستول: رگ مخصوص دیالیز", 740, 540, f0 + .4, "dark")}
{lab("از بازوی دیگه بگیرید", 540, 1130, f0 + 1.9, "ok")}
</section>""")

    # ---------- 8. alarm ----------
    z0, z1 = S["alarm"]
    rows = "".join(f'<p style="font-weight:900; font-size:68px; color:{BAD}; line-height:1.7; {an("up", .4, z0 + .3 + k * .55)}">{s}</p>'
                   for k, s in enumerate(("درد سینه", "تنگی نفس", "ضعف ناگهانی")))
    out.append(f"""<section data-scene="alarm">
<div style="position:absolute; left:90px; right:90px; top:270px; border:8px solid {BAD}; border-radius:40px; background:#FDECEC;
  padding:60px 40px; text-align:center; {an("pop", .5, z0 + .1)}">{rows}
  <p style="margin-top:40px; font-weight:900; font-size:240px; color:{BAD}; line-height:1.1; {an("pulse", .9, z0 + 1.8, "infinite", "ease-in-out")}">۱۱۵</p>
  <p style="margin-top:20px; font-weight:700; font-size:50px; color:#7A271A;">منتظر عدد بعدی نمونید</p>
</div></section>""")
    return STYLE.replace("/*X*/", "\n".join(css)) + "".join(out)


STYLE = """<style>
/*X*/
@keyframes inflate { from { transform: scale(.93, .86); } to { transform: scale(1.05, 1.1); } }
@keyframes breathe { 0%, 100% { transform: scale(.94); } 50% { transform: scale(1.04); } }
@keyframes along { 0% { offset-distance: 0%; opacity: 0; } 12%, 88% { opacity: 1; } 100% { offset-distance: 100%; opacity: 0; } }
@keyframes flow { from { transform: translateX(-40px); } to { transform: translateX(1220px); } }
@keyframes surge { 0% { transform: translateX(0); } 45%, 100% { transform: translateX(96px); } }
@keyframes drift { from { transform: translateX(0); } to { transform: translateX(96px); } }
@keyframes jitter { 0%, 100% { transform: translateX(0); } 40% { transform: translateX(18px); } }
@keyframes push { 0%, 100% { transform: translateY(-12px); } 50% { transform: translateY(26px); } }
@keyframes rise { 0%, 100% { transform: translateY(12px); opacity: .5; } 50% { transform: translateY(-22px); opacity: 1; } }
@keyframes draw { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
@keyframes dash { to { stroke-dashoffset: -68; } }
@keyframes thump { 0% { transform: scale(1); } 18% { transform: scale(1.07); } 100% { transform: scale(1); } }
@keyframes blink { 0%, 100% { opacity: .15; } 45% { opacity: 1; } }
@keyframes beat { 0% { transform: scale(1); } 18% { transform: scale(.82); } 45%, 100% { transform: scale(1); } }
@keyframes rest { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
@keyframes pulse2 { 0%, 100% { transform: scale(.85); } 50% { transform: scale(1.25); } }
@keyframes glow { 0%, 100% { stroke-width: 30; } 50% { stroke-width: 40; } }
@keyframes nod { 0%, 100% { transform: rotate(0); } 50% { transform: rotate(1.6deg); } }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes dropin { from { opacity: 0; transform: translateY(-260px); } to { opacity: 1; transform: none; } }
</style>"""
