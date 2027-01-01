"""Scenes for «توضیح کامل» ep.5: how a resting 12-lead ECG works — heart's own electricity, 10 electrodes,
12 views (6 limb leads in the frontal plane, 6 chest leads in the horizontal plane), P / QRS on paper,
why to lie still and warm, emergency signs. Flat vector, real colours (white electrodes with grey gel,
IEC lead colours, pink ECG paper). Called by scripts/reel_explain.py."""
import math

SKIN, SKIN_D = "#E2AE8C", "#C98F6C"
GOWN, GOWN_D = "#BFD7EA", "#8FB3CF"
BED, BED_D = "#F4F1EA", "#D8D2C4"
INK, GREY = "#1B2430", "#97A3AE"
MUS, MUS_D, ATR = "#C8474F", "#8E2A31", "#D9666C"
SPARK = "#FFC83D"
PAPER, GRID, GRID_B, TRACE = "#FFF3F3", "#F6C9CC", "#EE9DA3", "#1B2430"
BAD, OK = "#B42318", "#166534"
# IEC colours (used in Iran/Europe): limbs R red, L yellow, F green, N black; chest C1..C6
LIMB_C = {"R": "#D92D20", "L": "#F5C518", "F": "#2E9F4D", "N": "#1B1B1B"}
CHEST_C = ["#D92D20", "#F5C518", "#2E9F4D", "#8B5A2B", "#1B1B1B", "#7A3FA0"]
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n):
    return str(n).translate(FA)


def an(name, dur, delay, it="1", ease="ease", fill="both"):
    return f"animation: {name} {dur:.3f}s {ease} {delay:.3f}s {it} {fill};"


def lab(text, x, y, t, cls="", dur=0.5, until=None):
    inner = (f'<div style="position:absolute; left:{x}px; top:{y}px; transform:translateX(-50%);">'
             f'<p class="lab {cls}" style="position:relative; {an("pop", dur, t)}">{text}</p></div>')
    return inner if until is None else f'<div style="{an("fadeout", .3, until)}">{inner}</div>'


def show(inner, t0, t1=None, d=.35):
    if t1 is not None:
        inner = f'<g style="{an("fadeout", d, t1)}">{inner}</g>'
    return inner if t0 is None else f'<g style="{an("fadein", d, t0)}">{inner}</g>'


def popg(inner, t, x, y, d=.45):
    """SVG group that pops in at t, scaling around (x, y)."""
    return (f'<g style="transform-box: view-box; transform-origin: {x}px {y}px; {an("pop", d, t)}">{inner}</g>')


def title(text, t=0.0, until=None):
    inner = (f'<div style="position:absolute; left:0; right:0; top:170px; text-align:center;">'
             f'<p style="display:inline-block; background:#0F2D4A; color:#fff; font-weight:900; font-size:56px; padding:14px 44px; '
             f'border-radius:40px; {an("up", .5, t)}">{text}</p></div>')
    return inner if until is None else f'<div style="{an("fadeout", .3, until)}">{inner}</div>'


def ecg(x0, y0, w, beats, amp, noise=0.0, seed=1, n=600):
    """Polyline points of a lead-II-like rhythm: P, QRS, T per beat. noise > 0 adds muscle tremor."""
    pts = []
    for i in range(n + 1):
        u = i / n
        ph = (u * beats) % 1
        g = lambda c, s: math.exp(-((ph - c) / s) ** 2)
        v = .13 * g(.18, .035) - .09 * g(.335, .010) + 1.0 * g(.36, .011) - .26 * g(.385, .012) + .30 * g(.60, .05)
        if noise:
            v += noise * (math.sin(i * 1.9 + seed) * .5 + math.sin(i * 3.7 + seed * 2) * .35 + math.sin(i * 0.7 + seed) * .25)
        pts.append(f"{x0 + u * w:.1f},{y0 - v * amp:.1f}")
    return " ".join(pts)


def trace(x0, y0, w, beats, amp, t, dur, color=TRACE, sw=6, noise=0.0, seed=1, loop=False):
    return (f'<polyline points="{ecg(x0, y0, w, beats, amp, noise, seed)}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linejoin="round" pathLength="1000" stroke-dasharray="1000" '
            f'style="{an("draw", dur, t, "infinite" if loop else "1", "linear")}"/>')


def paper(x, y, w, h, small=20):
    lines = []
    for k in range(0, w + 1, small):
        lines.append(f'<line x1="{x + k}" y1="{y}" x2="{x + k}" y2="{y + h}" stroke="{GRID_B if k % (small * 5) == 0 else GRID}" stroke-width="{2 if k % (small * 5) == 0 else 1}"/>')
    for k in range(0, h + 1, small):
        lines.append(f'<line x1="{x}" y1="{y + k}" x2="{x + w}" y2="{y + k}" stroke="{GRID_B if k % (small * 5) == 0 else GRID}" stroke-width="{2 if k % (small * 5) == 0 else 1}"/>')
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PAPER}"/>' + "".join(lines) + \
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{GRID_B}" stroke-width="4"/>'


def electrode(x, y, color, r=22):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" stroke="#C9D1D8" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * .42:.1f}" fill="#9AA6B1"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * .2:.1f}" fill="{color}"/>')


# patient, front view, lying on a bed (seen from above); coordinates at s=1 around (0, 0)
WRISTS = {"R": (-205, 70), "L": (205, 70)}            # patient's right = viewer's left
ANKLES = {"F": (78, 505), "N": (-78, 505)}           # F = left leg, N = right leg (neutral)
CHEST = [(-24, -205), (24, -205), (50, -178), (74, -152), (112, -150), (146, -146)]


def patient(cx, cy, s=1.0, blanket=False, arm_style="", inner=""):
    leg = f'<path d="M-120 60 L-40 60 L-50 520 L-110 520 Z M40 60 L120 60 L110 520 L50 520 Z" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>'
    arms = (f'<g style="transform-box: fill-box; transform-origin: 50% 0%; {arm_style}">'
            f'<path d="M-170 -300 Q-215 -120 -212 70 L-186 82 Q-180 -100 -138 -270 Z" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/><ellipse cx="-199" cy="112" rx="21" ry="36" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/></g>'
            f'<path d="M170 -300 Q215 -120 212 70 L186 82 Q180 -100 138 -270 Z" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>')
    ext = (f'<ellipse cx="199" cy="112" rx="21" ry="36" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>'
           f'<ellipse cx="-80" cy="540" rx="34" ry="30" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>'
           f'<ellipse cx="80" cy="540" rx="34" ry="30" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>')
    torso = (f'<path d="M-160 -320 Q0 -360 160 -320 L150 80 Q0 110 -150 80 Z" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>'
             f'<path d="M-150 -60 Q0 -40 150 -60 L150 80 Q0 110 -150 80 Z" fill="{GOWN}" stroke="{GOWN_D}" stroke-width="3"/>'
             f'<path d="M-60 -290 Q0 -250 60 -290" fill="none" stroke="{SKIN_D}" stroke-width="3" opacity=".6"/>')
    head = (f'<rect x="-34" y="-378" width="68" height="50" fill="{SKIN}"/>'
            f'<ellipse cx="0" cy="-440" rx="72" ry="84" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="3"/>'
            f'<path d="M-70 -470 Q-60 -540 0 -530 Q60 -540 70 -470 Q50 -505 0 -500 Q-50 -505 -70 -470 Z" fill="#B8B4AE"/>'
            f'<path d="M-30 -440 q8 6 16 0 M14 -440 q8 6 16 0" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>'
            f'<path d="M-18 -398 q18 10 36 0" stroke="{SKIN_D}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    cover = (f'<path d="M-235 -60 L235 -60 L225 560 L-225 560 Z" fill="#E9A25B" stroke="#C47F3E" stroke-width="4"/>'
             f'<path d="M-235 -60 L235 -60 L235 -20 L-235 -20 Z" fill="#F3C08A"/>' if blanket else "")
    return f'<g transform="translate({cx} {cy}) scale({s})">{ext}{leg}{torso}{arms}{head}{cover}{inner}</g>'


def bed(cx, cy, s=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({s})"><rect x="-300" y="-600" width="600" height="1200" rx="40" fill="{BED}" stroke="{BED_D}" stroke-width="6"/>'
            f'<rect x="-170" y="-570" width="340" height="150" rx="50" fill="#FFFFFF" stroke="{BED_D}" stroke-width="4"/></g>')


def heart(cx, cy, s=1.0, style="", glow_t=None, period=1.2):
    """Front view; patient's right atrium on the viewer's left, apex down to the viewer's right."""
    flash = ""
    if glow_t is not None:
        flash = (f'<g style="{an("flash", period, glow_t, "infinite", "linear")}">'
                 f'<ellipse cx="-95" cy="-120" rx="108" ry="78" fill="{SPARK}" opacity=".55"/><ellipse cx="92" cy="-138" rx="92" ry="68" fill="{SPARK}" opacity=".55"/></g>'
                 f'<g style="{an("flash", period, glow_t + period * .33, "infinite", "linear")}">'
                 f'<path d="M-180 -40 Q-190 130 40 290 Q115 318 152 252 Q222 118 182 -52 Z" fill="{SPARK}" opacity=".5"/></g>')
    return f"""<g transform="translate({cx} {cy}) scale({s})"><g style="transform-box: fill-box; transform-origin: center; {style}">
  <path d="M10 -170 Q10 -330 120 -330 Q215 -330 215 -230 L215 -170" fill="none" stroke="{MUS_D}" stroke-width="58" stroke-linecap="round"/>
  <path d="M-60 -170 L-60 -300" stroke="#5B6FA8" stroke-width="46" stroke-linecap="round"/>
  <ellipse cx="-95" cy="-120" rx="110" ry="80" fill="{ATR}" stroke="{MUS_D}" stroke-width="6"/>
  <ellipse cx="92" cy="-138" rx="95" ry="70" fill="{ATR}" stroke="{MUS_D}" stroke-width="6"/>
  <path d="M-190 -60 Q-200 130 40 300 Q120 330 160 260 Q232 120 190 -70 Q0 -20 -190 -60 Z" fill="{MUS}" stroke="{MUS_D}" stroke-width="6"/>
  <path d="M-10 -40 Q10 120 92 282" fill="none" stroke="{MUS_D}" stroke-width="5" opacity=".7"/>
  {flash}</g></g>"""


def eye(x, y, ang, t, num):
    """A small 'view' marker looking toward the heart from angle ang (deg, screen coords)."""
    a = math.radians(ang)
    dx, dy = -math.cos(a), -math.sin(a)
    x2, y2 = x + dx * 120, y + dy * 120
    return popg(f'<line x1="{x}" y1="{y}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#0E6E78" stroke-width="8" stroke-dasharray="14 10" '
                f'style="{an("dash", .8, t, "infinite", "linear")}"/>'
                f'<circle cx="{x}" cy="{y}" r="44" fill="#fff" stroke="#0E6E78" stroke-width="6"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="26" ry="16" fill="none" stroke="#0E6E78" stroke-width="5"/>'
                f'<circle cx="{x}" cy="{y}" r="8" fill="#0E6E78"/>'
                f'<text x="{x}" y="{y - 56}" text-anchor="middle" font-size="34" font-weight="900" fill="#0E6E78">{fa(num)}</text>', t, x, y)


def counter(vals, x, y, size, t0, t1, color=INK):
    st, out = (t1 - t0) / len(vals), []
    for k, v in enumerate(vals):
        a = t0 + k * st
        out.append(show(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="900" fill="{color}">{v}</text>',
                        a, a + st if k < len(vals) - 1 else None, .02))
    return "".join(out)


def minis(cx, cy, t0, step, cols=3, w=250, h=118, gap=22, names=None):
    names = names or ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
    rows = math.ceil(len(names) / cols)
    W = cols * w + (cols - 1) * gap
    Ht = rows * h + (rows - 1) * gap
    out = []
    for k, nm in enumerate(names):
        r, c = divmod(k, cols)
        x = cx - W / 2 + c * (w + gap)
        y = cy - Ht / 2 + r * (h + gap)
        inv = -1 if nm in ("aVR", "V1") else 1
        body = (paper(x, y, w, h, 12) + trace(x + 6, y + h * .62, w - 12, 2, 46 * inv, t0 + k * step + .1, .9, sw=3)
                + f'<text x="{x + 14}" y="{y + 30}" font-size="24" font-weight="700" fill="#7A2E33" direction="ltr">{nm}</text>')
        out.append(popg(body, t0 + k * step, x + w / 2, y + h / 2, .35))
    return "".join(out)


def html(T):
    L, S = T["L"], T["scene"]
    out = []

    # ---------- 0. hook: 10 electrodes pop in by 1.2 s, 12 views fan out by 2.5 s ----------
    h0, h1 = S["hook"]
    ptx, pty, ps = 540, 860, .95
    dots = []
    places = [WRISTS["R"], WRISTS["L"], ANKLES["N"], ANKLES["F"]] + CHEST
    cols = [LIMB_C["R"], LIMB_C["L"], LIMB_C["N"], LIMB_C["F"]] + CHEST_C
    for k, ((x, y), c) in enumerate(zip(places, cols)):
        X, Y = ptx + x * ps, pty + y * ps
        dots.append(popg(electrode(X, Y, c, 20), .15 + k * .1, X, Y, .3))
    out.append(f"""<section data-scene="hook"><svg viewBox="0 0 1080 1920">
  <g style="{an("fadeout", .4, 1.9)}">{bed(540, 900, .95)}{patient(ptx, pty, ps)}{"".join(dots)}
    <g style="{an("fadein", .2, .2)}"><rect x="760" y="330" width="250" height="130" rx="30" fill="#fff" stroke="#0F2D4A" stroke-width="6"/>
    {counter([fa(i) for i in range(1, 11)], 885, 425, 80, .15, 1.15, "#0F2D4A")}</g></g>
  <g style="{an("fadein", .3, 1.9)}">{minis(540, 840, 1.95, .05)}
    <g style="transform-box: view-box; transform-origin: 540px 1330px; {an("stamp", .6, 2.55)}">
      <rect x="380" y="1260" width="320" height="130" rx="34" fill="#0E6E78"/>
      <text x="540" y="1350" text-anchor="middle" font-size="76" font-weight="900" fill="#fff">{fa(12)} نما</text></g></g>
  <g style="{an("fadeout", .3, 1.9)}"><text x="885" y="510" text-anchor="middle" font-size="42" font-weight="900" fill="#0F2D4A">چسب</text></g>
</svg>
{title("نوار قلب در منزل چطور کار می‌کنه؟", 0.0)}
</section>""")

    # ---------- 1. safe: it only listens; nothing goes in; painless ----------
    a0, a1 = S["safe"]
    out.append(f"""<section data-scene="safe"><svg viewBox="0 0 1080 1920">
  <rect x="80" y="420" width="420" height="720" rx="60" fill="{SKIN}" stroke="{SKIN_D}" stroke-width="5"/>
  {popg(electrode(290, 700, CHEST_C[0], 70), a0 + .1, 290, 700)}
  <path d="M290 700 Q520 700 560 820 Q600 940 760 940" fill="none" stroke="{CHEST_C[0]}" stroke-width="12" stroke-linecap="round"/>
  <rect x="700" y="820" width="300" height="230" rx="26" fill="#E9EDF1" stroke="#9AA6B1" stroke-width="5"/>
  <rect x="725" y="845" width="250" height="140" rx="12" fill="#10171F"/>
  {trace(735, 935, 230, 2, 60, a0 + .5, 1.4, "#4ADE80", 4, loop=True)}
  <circle cx="0" cy="0" r="14" fill="{SPARK}" style="offset-path: path('M290 700 Q520 700 560 820 Q600 940 760 940'); offset-rotate: 0deg; {an("travel", 1.2, a0, "infinite", "linear")}"/>
  <g style="{an("fadein", .3, a0 + 1.4)}">
    <path d="M760 1130 L340 1130" stroke="{BAD}" stroke-width="14" stroke-linecap="round"/>
    <path d="M340 1130 l40 -28 M340 1130 l40 28" stroke="{BAD}" stroke-width="14" stroke-linecap="round"/>
    <path d="M500 1070 L600 1190 M600 1070 L500 1190" stroke="{BAD}" stroke-width="18" stroke-linecap="round" style="{an("pop", .4, a0 + 1.9)}"/></g>
  <g style="transform-box: view-box; transform-origin: 540px 1330px; {an("stamp", .6, a0 + 2.6)}">
    <rect x="330" y="1260" width="420" height="130" rx="34" fill="{OK}"/>
    <text x="540" y="1350" text-anchor="middle" font-size="70" font-weight="900" fill="#fff">درد نداره ✓</text></g>
</svg>
{lab("فقط برق خودِ قلب رو ثبت می‌کنه", 540, 250, a0 + .4, "dark")}
{lab("هیچ برقی وارد بدن نمی‌شه", 540, 1000, a0 + 1.6, "bad")}
</section>""")

    # ---------- 2. heart: spark from the top (SA node), upper chambers then lower chambers ----------
    c0, c1 = S["heart"]
    t3 = L[3][0]
    hx, hy, hs = 540, 820, 1.25
    sa = (hx + -150 * hs, hy + -165 * hs)
    av = (hx + -15 * hs, hy + -45 * hs)
    path = f"M{sa[0]:.0f} {sa[1]:.0f} Q{hx - 60:.0f} {hy - 130:.0f} {av[0]:.0f} {av[1]:.0f} L{hx + 10:.0f} {hy + 120:.0f} Q{hx + 60:.0f} {hy + 300:.0f} {hx + 115:.0f} {hy + 330:.0f}"
    out.append(f"""<section data-scene="heart"><svg viewBox="0 0 1080 1920">
  {heart(hx, hy, hs, an("beat", 1.2, t3, "infinite", "ease-out"), glow_t=t3)}
  <path d="{path}" fill="none" stroke="{SPARK}" stroke-width="12" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000"
    style="{an("draw", 1.2, c0 + 1.2, "infinite", "linear")}"/>
  <g style="transform-box: view-box; transform-origin: {sa[0]:.0f}px {sa[1]:.0f}px; {an("glowbig", .9, c0 + .3, "infinite", "ease-in-out")}">
    <circle cx="{sa[0]:.0f}" cy="{sa[1]:.0f}" r="30" fill="{SPARK}"/><circle cx="{sa[0]:.0f}" cy="{sa[1]:.0f}" r="56" fill="{SPARK}" opacity=".35"/></g>
  <circle cx="{av[0]:.0f}" cy="{av[1]:.0f}" r="16" fill="{SPARK}" style="{an("blink", 1.2, c0 + 1.5, "infinite", "linear")}"/>
</svg>
{lab("نقطهٔ شروع: گرهٔ سینوسی", 300, 420, c0 + .6, "dark", until=t3)}
{lab("حفره‌های بالا (دهلیزها)", 540, 390, t3 + .2)}
{lab("حفره‌های پایین (بطن‌ها)", 640, 1330, t3 + 1.2)}
</section>""")

    # ---------- 3. skin: the signal reaches the skin; the electrode records it ----------
    k0, k1 = S["skin"]
    rip = "".join(f'<circle cx="330" cy="820" r="120" fill="none" stroke="{SPARK}" stroke-width="10" '
                  f'style="transform-box: fill-box; transform-origin: center; {an("ripple", 1.8, k0 + d, "infinite", "ease-out")}"/>' for d in (0, .6, 1.2))
    out.append(f"""<section data-scene="skin"><svg viewBox="0 0 1080 1920">
  <rect x="0" y="330" width="760" height="1000" fill="#F6E1D3"/>
  <rect x="740" y="330" width="50" height="1000" fill="{SKIN}"/><rect x="780" y="330" width="14" height="1000" fill="{SKIN_D}"/>
  {heart(330, 840, .65, an("beat", 1.2, k0, "infinite", "ease-out"))}
  {rip}
  <g transform="translate(820 820) rotate(90)">{electrode(0, 0, CHEST_C[3], 46)}</g>
  <path d="M846 820 Q960 820 960 640 L960 420" fill="none" stroke="{CHEST_C[3]}" stroke-width="12" stroke-linecap="round"/>
  <circle cx="0" cy="0" r="14" fill="{SPARK}" style="offset-path: path('M846 820 Q960 820 960 640 L960 420'); offset-rotate: 0deg; {an("travel", 1.2, k0 + .5, "infinite", "linear")}"/>
  <rect x="820" y="230" width="240" height="190" rx="20" fill="#10171F" stroke="#9AA6B1" stroke-width="5"/>
  {trace(832, 345, 216, 2, 70, k0 + 1.0, 1.6, "#4ADE80", 4, loop=True)}
</svg>
{lab("برق قلب تا پوست می‌رسه", 380, 400, k0 + .4, "dark")}
{lab("پوست", 770, 1320, k0 + 1.2)}
{lab("چسب فقط گوش می‌ده", 640, 1100, k0 + 2.0, "ok")}
</section>""")

    # ---------- 4. count: 6 on the chest, 4 on wrists and ankles (IEC colours) ----------
    n0, n1 = S["count"]
    ptx, pty, ps = 540, 860, .95
    ch = []
    for k, ((x, y), c) in enumerate(zip(CHEST, CHEST_C)):
        X, Y = ptx + x * ps, pty + y * ps
        ch.append(popg(electrode(X, Y, c, 20), n0 + .3 + k * .35, X, Y, .35))
    lm = []
    for k, (key, (x, y)) in enumerate([("R", WRISTS["R"]), ("L", WRISTS["L"]), ("N", ANKLES["N"]), ("F", ANKLES["F"])]):
        X, Y = ptx + x * ps, pty + y * ps
        lm.append(popg(electrode(X, Y, LIMB_C[key], 22), n0 + 2.6 + k * .4, X, Y, .35))
    out.append(f"""<section data-scene="count"><svg viewBox="0 0 1080 1920">
  {bed(540, 900, .95)}{patient(ptx, pty, ps)}{"".join(ch)}{"".join(lm)}
  <g transform="translate(150 300)"><rect x="-110" y="-70" width="220" height="140" rx="30" fill="#fff" stroke="{INK}" stroke-width="5"/>
    {counter([fa(i) for i in range(1, 7)], 0, 34, 84, n0 + .3, n0 + 2.4)}</g>
  <g transform="translate(930 300)" style="{an("fadein", .3, n0 + 2.5)}"><rect x="-110" y="-70" width="220" height="140" rx="30" fill="#fff" stroke="{INK}" stroke-width="5"/>
    {counter([fa(i) for i in range(1, 5)], 0, 34, 84, n0 + 2.6, n0 + 4.2)}</g>
</svg>
{lab("سینه", 150, 400, n0 + .5)}
{lab("مچ دست و پا", 930, 400, n0 + 2.7)}
</section>""")

    # ---------- 5. limb leads: 6 views in the vertical (frontal) plane, hexaxial angles ----------
    m0, m1 = S["limb"]
    hx, hy = 540, 820
    angs = [(0, "I"), (-30, "aVL"), (60, "II"), (90, "aVF"), (120, "III"), (-150, "aVR")]
    eyes = "".join(eye(hx + 380 * math.cos(math.radians(a)), hy + 380 * math.sin(math.radians(a)), a, m0 + .4 + k * .55, k + 1)
                   for k, (a, _) in enumerate(angs))
    out.append(f"""<section data-scene="limb"><svg viewBox="0 0 1080 1920">
  <circle cx="{hx}" cy="{hy}" r="380" fill="none" stroke="#C7D2DB" stroke-width="4" stroke-dasharray="12 14"/>
  {heart(hx, hy + 20, .62, an("beat", 1.2, m0, "infinite", "ease-out"))}
  {eyes}
</svg>
{lab("نما از رو‌به‌رو؛ مثل یه صفحهٔ ایستاده", 540, 260, m0 + .3, "dark")}
{lab("چسب‌های دست و پا", 540, 1300, m0 + 1.0)}
</section>""")

    # ---------- 6. chest leads: 6 more views in the horizontal plane, front to the left side ----------
    q0, q1 = S["chest"]
    cx, cy = 540, 820
    arc = []
    for k in range(6):
        a = math.radians(-112 + k * 22)               # front (top of screen) sweeping to the patient's left (screen right)
        x, y = cx + 360 * math.cos(a), cy + 300 * math.sin(a)
        arc.append(eye(round(x), round(y), math.degrees(a), q0 + .4 + k * .5, k + 7))
    out.append(f"""<section data-scene="chest"><svg viewBox="0 0 1080 1920">
  <ellipse cx="{cx}" cy="{cy}" rx="330" ry="250" fill="#F6E1D3" stroke="{SKIN_D}" stroke-width="6"/>
  <circle cx="{cx}" cy="{cy + 170}" r="44" fill="#E7E2DA" stroke="#B9B1A4" stroke-width="4"/>
  <ellipse cx="{cx - 170}" cy="{cy + 20}" rx="110" ry="150" fill="#F2C7C7" opacity=".8"/>
  <ellipse cx="{cx + 190}" cy="{cy + 40}" rx="100" ry="140" fill="#F2C7C7" opacity=".8"/>
  <g transform="translate({cx + 40} {cy - 40})"><g style="transform-box: fill-box; transform-origin: center; {an("beat", 1.2, q0, "infinite", "ease-out")}">
    <ellipse cx="0" cy="0" rx="120" ry="95" fill="{MUS}" stroke="{MUS_D}" stroke-width="6" transform="rotate(-25)"/></g></g>
  {"".join(arc)}
</svg>
{lab("برش افقی سینه", 540, 260, q0 + .3, "dark")}
{lab("جلوی سینه", 230, 560, q0 + .6)}
{lab("پهلوی چپ", 900, 910, q0 + 2.9)}
</section>""")

    # ---------- 7. twelve: 6 + 6 = 12 views of one heart ----------
    w0, w1 = S["twelve"]
    out.append(f"""<section data-scene="twelve"><svg viewBox="0 0 1080 1920">
  {minis(540, 760, w0 + .1, .12)}
  <g style="transform-box: view-box; transform-origin: 540px 1320px; {an("stamp", .6, w0 + 1.8)}">
    <rect x="280" y="1250" width="520" height="130" rx="34" fill="#0E6E78"/>
    <text x="540" y="1340" text-anchor="middle" font-size="72" font-weight="900" fill="#fff">{fa(6)} + {fa(6)} = {fa(12)}</text></g>
</svg>
{lab("۱۲ نما از یه قلب", 540, 250, w0 + .3, "dark")}
</section>""")

    # ---------- 8. paper: P (upper chambers) then the sharp QRS (lower chambers) ----------
    p0, p1 = S["paper"]
    t10 = L[10][0]
    px, py, pw, ph = 60, 520, 960, 560
    base = py + 360
    bw = pw / 2.5                                                  # one beat width
    p_x, r_x = px + bw * .18 + bw, px + bw * .36 + bw              # second beat's P and R
    out.append(f"""<section data-scene="paper"><svg viewBox="0 0 1080 1920">
  {paper(px, py, pw, ph, 24)}
  {trace(px + 10, base, pw - 20, 2.5, 260, p0 + .2, 2.4, TRACE, 7)}
  <g style="{an("fadein", .3, p0 + 2.0)}"><circle cx="{p_x:.0f}" cy="{base - 40}" r="60" fill="none" stroke="#2563EB" stroke-width="7"
    style="transform-box: fill-box; transform-origin: center; {an("pulse", 1.0, p0 + 2.0, "infinite", "ease-in-out")}"/></g>
  <g style="{an("fadein", .3, t10 + .2)}"><rect x="{r_x - 50:.0f}" y="{base - 300}" width="100" height="360" rx="24" fill="none" stroke="{BAD}" stroke-width="7"
    style="transform-box: fill-box; transform-origin: center; {an("pulse", 1.0, t10 + .2, "infinite", "ease-in-out")}"/></g>
  {heart(250, 1290, .32, glow_t=p0 + 2.0, period=1.6)}
</svg>
{lab("کاغذ نوار قلب", 540, 400, p0 + .3, "dark")}
{lab("موج کوچیک: حفره‌های بالا", 560, 1110, p0 + 2.2)}
{lab("خط تیز: حفره‌های پایین", 640, 1210, t10 + .3, "bad")}
</section>""")

    # ---------- 9. doctor: reading the strip is the doctor's job ----------
    d0, d1 = S["doctor"]
    out.append(f"""<section data-scene="doctor"><svg viewBox="0 0 1080 1920">
  <g style="{an("slidein", .8, d0 + .1)}">
    <rect x="300" y="360" width="480" height="680" rx="30" fill="#C8A47A" stroke="#9C7C55" stroke-width="6"/>
    <rect x="430" y="330" width="220" height="70" rx="18" fill="#9AA6B1"/>
    <rect x="340" y="430" width="400" height="580" rx="10" fill="#fff"/>
    {paper(360, 470, 360, 150, 12)}{trace(366, 570, 348, 3, 70, d0 + .8, 1.2, TRACE, 4)}
    {paper(360, 650, 360, 150, 12)}{trace(366, 750, 348, 3, 70, d0 + 1.2, 1.2, TRACE, 4)}
    <rect x="370" y="840" width="300" height="16" rx="8" fill="#DCE3E9"/><rect x="370" y="880" width="220" height="16" rx="8" fill="#DCE3E9"/></g>
  <g style="{an("fadein", .4, d0 + 1.4)}">
    <path d="M200 1120 Q200 1260 300 1260 Q400 1260 400 1120" fill="none" stroke="#3A4654" stroke-width="12"/>
    <circle cx="200" cy="1110" r="14" fill="#3A4654"/><circle cx="400" cy="1110" r="14" fill="#3A4654"/>
    <path d="M300 1260 L300 1320 Q300 1380 380 1380 L520 1380" fill="none" stroke="#3A4654" stroke-width="12"/>
    <circle cx="560" cy="1380" r="44" fill="#9AA6B1" stroke="#3A4654" stroke-width="8" style="transform-box: fill-box; transform-origin: center; {an("pulse", 1.0, d0 + 1.6, "infinite", "ease-in-out")}"/></g>
</svg>
{lab("تفسیر: کار پزشک", 540, 230, d0 + .5, "dark")}
{lab("پرستار نوار رو می‌گیره", 780, 1180, d0 + 1.8, "ok")}
</section>""")

    # ---------- 10. noise: movement, shivering, talking scribble the trace ----------
    z0, z1 = S["noise"]
    seg = (z1 - z0 - .3) / 3
    causes = [("حرکت", an("shake", .25, z0 + .2, "infinite", "ease-in-out")), ("لرز", ""), ("حرف‌زدن", "")]
    tr = []
    for k in range(3):
        t = z0 + .2 + k * seg
        tr.append(show(f'{paper(80, 300, 920, 300, 20)}{trace(90, 490, 900, 3, 130, t, seg * .9, TRACE, 5, noise=.18 + .06 * k, seed=k + 3)}', t, t + seg if k < 2 else None, .2))
    shiver = "".join(f'<path d="M{x} 1000 q-14 18 0 36 q14 18 0 36" fill="none" stroke="#2563EB" stroke-width="7" stroke-linecap="round" '
                     f'style="{an("blink", .4, z0 + .2 + seg, "infinite", "linear")}"/>' for x in (300, 780))
    bubble = (f'<g style="transform-box: view-box; transform-origin: 760px 520px; {an("pop", .4, z0 + .2 + 2 * seg)}">'
              f'<path d="M640 700 L700 640 L840 640 Q900 640 900 590 L900 520 Q900 470 840 470 L680 470 Q620 470 620 520 L620 590 Q620 640 660 640 Z" fill="#fff" stroke="{INK}" stroke-width="6"/>'
              f'<circle cx="700" cy="555" r="14" fill="{INK}"/><circle cx="760" cy="555" r="14" fill="{INK}"/><circle cx="820" cy="555" r="14" fill="{INK}"/></g>')
    out.append(f"""<section data-scene="noise"><svg viewBox="0 0 1080 1920">
  <g transform="translate(0 240)">{bed(540, 920, .62)}{patient(540, 900, .62, arm_style=an("shake", .25, z0 + .2, "6", "ease-in-out"))}</g>
  {shiver}
  {"".join(tr)}
  <g transform="translate(60 640)">{bubble}</g>
</svg>
{lab("حرکت", 540, 660, z0 + .3, "bad", until=z0 + .2 + seg)}
{lab("لرز", 540, 660, z0 + .3 + seg, "bad", until=z0 + .2 + 2 * seg)}
{lab("حرف‌زدن", 540, 660, z0 + .3 + 2 * seg, "bad")}
</section>""")

    # ---------- 11. still: warm, calm, lying down, not moving -> clean trace ----------
    s0, s1 = S["still"]
    checks = ["گرم", "آروم", "دراز کشیده", "بی‌حرکت"]
    ck = "".join(lab(f"✓ {w}", 190 + (k % 2) * 700, 1090 + (k // 2) * 110, s0 + .4 + k * .8, "ok") for k, w in enumerate(checks))
    out.append(f"""<section data-scene="still"><svg viewBox="0 0 1080 1920">
  {paper(80, 300, 920, 300, 20)}{trace(90, 490, 900, 3, 130, s0 + .3, 2.6, TRACE, 5)}
  <g transform="translate(0 260)">{bed(540, 920, .62)}{patient(540, 900, .62, blanket=True)}</g>
</svg>
{ck}
</section>""")

    # ---------- 12. alarm: emergency signs -> 115 now, don't wait for an ECG ----------
    e0, e1 = S["alarm"]
    signs = [("درد سینه", 260, 520), ("تنگی نفس", 820, 520), ("عرق سرد", 260, 800), ("غش", 820, 800)]
    icons = [
        '<path d="M-60 -20 Q-60 -70 -20 -70 Q0 -70 0 -40 Q0 -70 20 -70 Q60 -70 60 -20 Q60 30 0 70 Q-60 30 -60 -20 Z" fill="#fff"/><path d="M8 -50 L-14 6 L10 6 L-8 56" stroke="#B42318" stroke-width="10" fill="none" stroke-linecap="round"/>',
        '<path d="M-10 -60 L-10 0 Q-60 -10 -60 40 Q-60 70 -20 70 Q-10 40 -10 0 M10 -60 L10 0 Q60 -10 60 40 Q60 70 20 70 Q10 40 10 0" fill="#fff" stroke="#fff" stroke-width="8"/>',
        '<path d="M0 -60 Q40 0 40 30 Q40 70 0 70 Q-40 70 -40 30 Q-40 0 0 -60 Z" fill="#fff"/><path d="M-60 -30 Q-44 -6 -44 6 Q-44 22 -60 22 Q-76 22 -76 6 Q-76 -6 -60 -30 Z" fill="#fff"/>',
        '<circle cx="0" cy="0" r="60" fill="none" stroke="#fff" stroke-width="10"/><path d="M-30 -10 l20 20 m0 -20 l-20 20 M10 -10 l20 20 m0 -20 l-20 20" stroke="#fff" stroke-width="8"/>',
    ]
    sg = "".join(popg(f'<g transform="translate({x} {y})">{ic}</g>', e0 + .3 + k * .45, x, y) for k, ((_, x, y), ic) in enumerate(zip(signs, icons)))
    out.append(f"""<section data-scene="alarm"><svg viewBox="0 0 1080 1920">
  <rect x="60" y="320" width="960" height="1100" rx="60" fill="#B42318"/>
  {sg}
  <g style="transform-box: view-box; transform-origin: 540px 1180px; {an("pulse", 1.0, e0 + 2.4, "infinite", "ease-in-out")}">
    <g style="{an("fadein", .3, e0 + 2.2)}"><rect x="290" y="1080" width="500" height="200" rx="50" fill="#fff"/>
    <text x="540" y="1225" text-anchor="middle" font-size="150" font-weight="900" fill="#B42318">{fa(115)}</text></g></g>
</svg>
{"".join(lab(n, x, y + 90, e0 + .4 + k * .45) for k, (n, x, y) in enumerate(signs))}
{lab("منتظر نوار نمونید", 540, 960, e0 + 2.0, "dark")}
</section>""")

    return STYLE + "\n".join(out)


STYLE = """<style>
.sub { top: 1430px !important; }
.sub.hook { top: 1405px !important; }
@keyframes draw { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
@keyframes dash { to { stroke-dashoffset: -48; } }
@keyframes beat { 0% { transform: scale(1); } 14% { transform: scale(.93); } 40%, 100% { transform: scale(1); } }
@keyframes flash { 0% { opacity: 0; } 8% { opacity: 1; } 30%, 100% { opacity: 0; } }
@keyframes glowbig { 0%, 100% { transform: scale(.85); opacity: .6; } 50% { transform: scale(1.25); opacity: 1; } }
@keyframes blink { 0%, 100% { opacity: .15; } 45% { opacity: 1; } }
@keyframes ripple { from { transform: scale(.6); opacity: 1; } to { transform: scale(3.6); opacity: 0; } }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.07); } }
@keyframes stamp { 0% { opacity: 0; transform: scale(1.8) rotate(-8deg); } 60% { opacity: 1; transform: scale(.94) rotate(-3deg); } 100% { opacity: 1; transform: rotate(-3deg); } }
@keyframes shake { 0%, 100% { transform: rotate(0deg); } 50% { transform: rotate(7deg); } }
@keyframes travel { from { offset-distance: 0%; } to { offset-distance: 100%; } }
@keyframes slidein { from { opacity: 0; transform: translateX(-160px); } to { opacity: 1; transform: none; } }
</style>"""
