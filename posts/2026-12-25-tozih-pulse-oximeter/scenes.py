"""Scenes for «توضیح کامل» ep.4: how a fingertip pulse oximeter works, light to numbers, and how to get a fair reading.
Flat vector, real device colours (white/grey plastic clip, black OLED screen). Called by scripts/reel_explain.py."""

SKIN, SKIN_D, NAIL = "#E2AE8C", "#C98F6C", "#F2D3C4"
DARK, DARK_D, DARK_N = "#8A5A3C", "#6E452D", "#C9A08A"
COLD, COLD_D = "#C9B7C4", "#A8949F"
BODY, BODY_D, EDGE = "#F4F6F8", "#DDE3E8", "#A9B5BF"
OLED, INK = "#111418", "#1B2430"
SPO, PR = "#FFD23F", "#4FD1E8"
RED, RED_G, IR = "#E5262E", "rgba(229,38,46,.35)", "#7A2E52"
BLOOD, BLOOD_D, DEOXY, DEOXY_D = "#D7262F", "#8E1A22", "#7B2340", "#4E1328"
BAD, OK = "#B42318", "#166534"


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


def txt(s, x, y, size, color=INK, w=900, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}" fill="{color}" direction="ltr">{s}</text>'


def ticker(vals, x, y, size, t0, t1, color=INK):
    st, out = (t1 - t0) / len(vals), []
    for k, v in enumerate(vals):
        a = t0 + k * st
        out.append(show(txt(v, x, y, size, color), a, a + st if k < len(vals) - 1 else None, .02))
    return "".join(out)


def screen(x, y, s, spo, pr):
    """Black OLED panel 300x150 at s=1; spo / pr are SVG strings drawn inside (yellow SpO2 left, cyan pulse right)."""
    return f"""<g transform="translate({x} {y}) scale({s})">
  <rect x="0" y="0" width="300" height="150" rx="16" fill="{OLED}" stroke="#2A2F36" stroke-width="5"/>
  {txt("SpO2%", 78, 34, 22, SPO, 700)}{txt("PR bpm", 222, 34, 22, PR, 700)}
  <line x1="150" y1="20" x2="150" y2="130" stroke="#2A2F36" stroke-width="3"/>
  {spo}{pr}</g>"""


def finger(x, y, s=1.0, fill=SKIN, edge=SKIN_D, nail=NAIL, style=""):
    """Index finger lying left (hand) to right (tip), side view, tip at about x+760, centre line y."""
    return f"""<g transform="translate({x} {y}) scale({s})"><g style="{style}">
  <path d="M-80 -110 L560 -112 Q700 -116 750 -40 Q776 0 750 44 Q700 112 560 110 L-80 112 Z" fill="{fill}"/>
  <path d="M200 -112 Q210 0 200 112 M420 -112 Q430 0 420 112" fill="none" stroke="{edge}" stroke-width="6" opacity=".55"/>
  <path d="M560 -112 Q660 -134 730 -70 Q744 -56 722 -54 Q640 -70 560 -86 Z" fill="{nail}" stroke="{edge}" stroke-width="4"/></g></g>"""


def clip(x, y, s, inner_top="", inner_bot="", screen_svg="", jaw_style=""):
    """Fingertip clip around a finger whose centre line is at y; spans x..x+560 at s=1."""
    return f"""<g transform="translate({x} {y}) scale({s})">
  <g style="transform-box: fill-box; transform-origin: center bottom; {jaw_style}">
    <path d="M0 -150 Q0 -330 120 -330 L470 -330 Q560 -330 560 -240 L560 -150 Z" fill="{BODY}" stroke="{EDGE}" stroke-width="6"/>
    <path d="M20 -150 L540 -150 L540 -128 L20 -128 Z" fill="{BODY_D}"/>
    {screen_svg}{inner_top}
  </g>
  <path d="M0 150 L560 150 L560 260 Q560 330 480 330 L110 330 Q0 330 0 230 Z" fill="{BODY}" stroke="{EDGE}" stroke-width="6"/>
  <path d="M20 150 L540 150 L540 128 L20 128 Z" fill="{BODY_D}"/>
  <rect x="548" y="-160" width="60" height="320" rx="24" fill="{BODY_D}" stroke="{EDGE}" stroke-width="6"/>
  {inner_bot}</g>"""


def heart(x, y, s, style=""):
    return f"""<g transform="translate({x} {y}) scale({s})"><g style="transform-box: fill-box; transform-origin: center; {style}">
  <path d="M0 70 C-100 0 -84 -78 -36 -78 C-12 -78 0 -58 0 -48 C0 -58 12 -78 36 -78 C84 -78 100 0 0 70 Z" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="6"/>
  <path d="M-48 -40 Q-58 -20 -44 4" fill="none" stroke="#F0A0A4" stroke-width="9" stroke-linecap="round"/></g></g>"""


def html(T):
    L, S = T["L"], T["scene"]
    out = []

    # ---------- 1. the clip: two lights on top, a sensor below ----------
    c0, c1 = S["clip"]
    t1, t2 = L[1][0], L[2][0]
    led = f"""<rect x="250" y="-150" width="60" height="26" rx="8" fill="#3A3F46"/>
      {show(f'<circle cx="262" cy="-134" r="13" fill="{RED}" style="{an("glow", .9, t1, "infinite", "ease-in-out")}"/>', t1 + .2)}
      {show(f'<circle cx="298" cy="-134" r="13" fill="{IR}"/>', t1 + 1.0)}"""
    det = (f'<rect x="240" y="124" width="80" height="26" rx="6" fill="#2B3A4A"/>'
           + show(f'<rect x="250" y="128" width="60" height="14" rx="4" fill="#7FD3FF" style="{an("blink", .7, t2 + .3, "infinite", "linear")}"/>', t2 + .2))
    beams = (show("".join(f'<line x1="{262 + dx}" y1="-120" x2="{262 + dx}" y2="122" stroke="{RED}" stroke-width="10" stroke-dasharray="22 16" opacity=".75" '
                          f'style="{an("dash", .8, t1, "infinite", "linear")}"/>' for dx in (-8, 8)), t1 + .3)
             + show(f'<line x1="298" y1="-120" x2="298" y2="122" stroke="{IR}" stroke-width="10" stroke-dasharray="10 14" opacity=".8" '
                    f'style="{an("dash", .8, t1 + 1, "infinite", "linear")}"/>', t1 + 1.1))
    scr = screen(130, -300, .9, ticker(["--", "91", "96", "98"], 78, 118, 76, c0 + 1.2, c0 + 2.6, SPO), ticker(["--", "68", "72"], 222, 118, 76, c0 + 1.2, c0 + 2.6, PR))
    out.append(f"""<section data-scene="clip"><svg viewBox="0 0 1080 1920">
  {finger(-120, 860)}
  <g transform="translate(300 860)">{beams}</g>
  {clip(300, 860, 1.0, led, det, scr, an("close", .9, c0 + .1, ease="cubic-bezier(.3,1.4,.6,1)"))}
  <g style="{an("glowbig", 1.4, t1 + .2, "infinite", "ease-in-out")}">{show(f'<circle cx="562" cy="740" r="60" fill="{RED_G}"/>', t1 + .2)}</g>
</svg>
{lab("گیرهٔ نوک انگشت", 540, 300, c0 + .5, "dark", until=t1)}
{lab("عددها نمونه‌ان", 540, 300, t1 + .2)}
{lab("نور قرمز", 330, 1220, t1 + .5, "bad")}
{lab("مادون‌قرمز (نامرئی)", 760, 1220, t1 + 1.3)}
{lab("حسگر نور", 560, 1320, t2 + .4, "ok")}
</section>""")

    # ---------- 2. inside the fingertip: oxygen-rich vs oxygen-poor blood ----------
    b0, b1 = S["blood"]
    t4 = L[4][0]
    cells_hi = "".join(f'<g style="{an("drift", 3.0, b0 - k * .25, "infinite", "linear")}"><ellipse cx="{180 + (k * 71) % 300}" cy="{560 + (k * 53) % 260}" rx="38" ry="22" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="3"/></g>' for k in range(10))
    cells_lo = "".join(f'<g style="{an("drift", 3.0, b0 - k * .25, "infinite", "linear")}"><ellipse cx="{600 + (k * 71) % 300}" cy="{560 + (k * 53) % 260}" rx="38" ry="22" fill="{DEOXY}" stroke="{DEOXY_D}" stroke-width="3"/></g>' for k in range(10))
    mag = f"""<clipPath id="mg"><circle cx="540" cy="690" r="400"/></clipPath>
  <g clip-path="url(#mg)">
    <rect x="140" y="290" width="800" height="800" fill="#F1C3AE"/>
    <rect x="140" y="520" width="390" height="340" fill="#F5B9B0"/><rect x="550" y="520" width="390" height="340" fill="#E9B4B8"/>
    {cells_hi}{cells_lo}
    <rect x="530" y="290" width="20" height="800" fill="#fff"/>
    {"".join(f'<line x1="{x}" y1="300" x2="{x}" y2="520" stroke="{RED}" stroke-width="16" stroke-dasharray="26 16" style="{an("dashd", .8, b0, "infinite", "linear")}"/>' for x in (335, 745))}
    <line x1="335" y1="860" x2="335" y2="1080" stroke="{RED}" stroke-width="16" stroke-dasharray="26 16" style="{an("dashd", .8, b0, "infinite", "linear")}"/>
    <line x1="745" y1="860" x2="745" y2="1080" stroke="{RED}" stroke-width="5" stroke-dasharray="26 16" opacity=".6" style="{an("dashd", .8, b0, "infinite", "linear")}"/>
  </g>
  <circle cx="540" cy="690" r="400" fill="none" stroke="{INK}" stroke-width="16"/>"""
    big = f"""<g style="{an("pop", .5, t4 + .1)}">{screen(240, 1120, 2.0, ticker(["80", "88", "93", "96", "98"], 78, 118, 76, t4 + .3, t4 + 2.0, SPO), txt("72", 222, 118, 76, PR))}</g>"""
    out.append(f"""<section data-scene="blood"><svg viewBox="0 0 1080 1920">
  {show(mag, None, t4, .4)}
  {show(f'<g transform="translate(540 690) scale(.55) translate(-540 -690)">{mag.replace("id=\"mg\"", "id=\"mg2\"").replace("url(#mg)", "url(#mg2)")}</g>', t4, None, .4)}
  {show(big, t4)}
</svg>
{lab("زیر ذره‌بین: خون نوک انگشت", 540, 190, b0 + .3, "dark", until=t4)}
{lab("پراکسیژن", 335, 940, b0 + .8, "bad", until=t4)}
{lab("کم‌اکسیژن", 745, 940, b0 + 1.2, until=t4)}
{lab("نور بیشتری رد می‌شه", 335, 1130, b0 + 1.8, "ok", until=t4)}
{lab("نور کمتری رد می‌شه", 745, 1130, b0 + 2.2, until=t4)}
{lab("درصد اکسیژن خون؛ تخمین", 540, 1000, t4 + .6, "dark")}
</section>""")

    # ---------- 3. each heartbeat swells the fingertip a little: pulse ----------
    p0, p1 = S["pulse"]
    t6 = L[6][0]
    import math
    pts = []
    for i in range(241):
        u = i / 240
        ph = (u * 4) % 1
        yv = 60 * math.exp(-((ph - .25) / .08) ** 2) + 22 * math.exp(-((ph - .55) / .1) ** 2)
        pts.append(f"{165 + u * 120:.1f},{124 - yv * .9:.1f}")
    wave_svg = (f'<polyline points="{" ".join(pts)}" fill="none" stroke="{PR}" stroke-width="5" pathLength="1000" stroke-dasharray="1000" '
                f'style="{an("draw", 3.2, p0 + .4, "infinite", "linear")}"/>')
    out.append(f"""<section data-scene="pulse"><svg viewBox="0 0 1080 1920">
  {finger(-120, 700)}
  <g style="transform-origin: 300px 700px; {an("swell", .85, p0, "infinite", "ease-out")}">
    <path d="M-60 700 L620 700" stroke="{BLOOD}" stroke-width="44" stroke-linecap="round" opacity=".85"/>
    <path d="M-60 700 L620 700" stroke="#F0A0A4" stroke-width="10" stroke-linecap="round" opacity=".7"/>
  </g>
  {"".join(f'<path d="M{760 + k * 40} {600 - k * 22} Q{800 + k * 46} 700 {760 + k * 40} {800 + k * 22}" fill="none" stroke="{BLOOD}" stroke-width="10" stroke-linecap="round" style="{an("blink", .85, p0 + k * .1, "infinite", "linear")}"/>' for k in range(2))}
  {heart(250, 1090, 1.0, an("beat", .85, p0, "infinite", "ease-out"))}
  {screen(440, 980, 1.6, txt("98", 78, 118, 76, SPO), show(wave_svg, None, t6) + show(ticker(["--", "70", "72"], 222, 118, 76, t6 + .2, t6 + 1.2, PR), t6))}
</svg>
{lab("رگ نوک انگشت", 300, 470, p0 + .4, "dark")}
{lab("هر ضربان: کمی خون بیشتر", 540, 860, p0 + 1.0, "bad", until=t6)}
{lab("نبض", 860, 1280, t6 + .4, "ok")}
</section>""")

    # ---------- 4. nail polish blocks the light; false nail -> another finger ----------
    n0, n1 = S["nail"]
    t8 = L[8][0]
    tip = lambda x, nail, s=1.0, long=False: f"""<g transform="translate({x} 1020) scale({s})">
      <path d="M-110 420 L-110 -120 Q-110 -250 0 -250 Q110 -250 110 -120 L110 420 Z" fill="{SKIN}"/>
      <path d="M-80 {'-330' if long else -210} Q0 {'-380' if long else -250} 80 {'-330' if long else -210} L84 -40 Q0 -10 -84 -40 Z" fill="{nail}" stroke="{SKIN_D}" stroke-width="5"/>
      <path d="M-50 {'-300' if long else -190} Q-58 -120 -46 -60" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".45" fill="none"/></g>"""
    polish = f"""{tip(540, "#4A1530", 1.6)}
      <line x1="540" y1="150" x2="540" y2="560" stroke="{RED}" stroke-width="22" stroke-dasharray="34 20" style="{an("dashd", .7, n0, "infinite", "linear")}"/>
      <path d="M440 560 L640 720 M640 560 L440 720" stroke="{BAD}" stroke-width="28" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .35, n0 + 1.2)}"/>"""
    fake = f"""{tip(260, "#F3C6D3", 1.0, True)}{tip(540, NAIL)}{tip(820, NAIL)}
      <path d="M190 560 L330 700 M330 560 L190 700" stroke="{BAD}" stroke-width="22" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .3, t8 + .6)}"/>
      <path d="M300 420 Q420 300 520 420" fill="none" stroke="#2F7FB8" stroke-width="14" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .6, t8 + 1.2)}"/>
      <path d="M500 380 L524 424 L476 430" fill="none" stroke="#2F7FB8" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" style="{an("fadein", .2, t8 + 1.7)}"/>
      <path d="M490 600 L530 650 L600 560" fill="none" stroke="{OK}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" pathLength="1000" stroke-dasharray="1000" style="{an("draw", .4, t8 + 2.0)}"/>"""
    out.append(f"""<section data-scene="nail"><svg viewBox="0 0 1080 1920">
  {show(polish, None, t8, .3)}{show(fake, t8, None, .3)}
</svg>
{lab("لاک تیره", 540, 1240, n0 + .4, "dark", until=t8)}
{lab("نور رد نمی‌شه", 540, 1340, n0 + 1.4, "bad", until=t8)}
{lab("ناخن مصنوعی", 260, 1240, t8 + .4, "bad")}
{lab("انگشت دیگه", 620, 1240, t8 + 2.0, "ok")}
</section>""")

    # ---------- 5. a cold hand: warm it first ----------
    k0, k1 = S["cold"]
    w = k0 + 1.8
    flake = "".join(f'<line x1="0" y1="-60" x2="0" y2="60" transform="rotate({a})" stroke="#5FA8D3" stroke-width="12" stroke-linecap="round"/>' for a in (0, 60, 120))
    out.append(f"""<section data-scene="cold"><svg viewBox="0 0 1080 1920">
  {finger(-120, 860, 1.0, COLD, COLD_D, "#D9CDD8")}
  {show(finger(-120, 860), w, None, 1.2)}
  {clip(300, 860, 1.0, "", "", screen(130, -300, .9, show(ticker(["?", "84", "?", "90", "?"], 78, 118, 76, k0, w, "#9AA3AD"), None, w) + show(txt("97", 78, 118, 76, SPO), w + .9), show(txt("--", 222, 118, 76, "#9AA3AD"), None, w + .9) + show(txt("74", 222, 118, 76, PR), w + .9)))}
  <g transform="translate(220 470)">{show(f'<g style="transform-box: fill-box; transform-origin: center; {an("spin", 6, k0, "infinite", "linear")}">{flake}</g>', None, w)}</g>
  {show("".join(f'<path d="M{120 + k * 120} 1150 q-30 -50 0 -100 q30 -50 0 -100" fill="none" stroke="#E8743B" stroke-width="12" stroke-linecap="round" style="{an("rise", 1.2, w + k * .2, "infinite", "ease-in-out")}"/>' for k in range(3)), w)}
</svg>
{lab("دست سرد", 300, 1210, k0 + .3, "bad", until=w)}
{lab("عدد بی‌ثبات", 690, 300, k0 + .7, "bad", until=w + .6)}
{lab("گرم شد", 300, 1210, w + .4, "ok")}
</section>""")

    # ---------- 6. sitting still, hand below heart; wait for a steady number ----------
    s0, s1 = S["still"]
    t11 = L[11][0]
    out.append(f"""<section data-scene="still"><svg viewBox="0 0 1080 1920">
  <rect x="-10" y="1300" width="1100" height="200" fill="#E7DDD0"/>
  <rect x="150" y="520" width="90" height="680" rx="40" fill="#B98F6A"/>
  <rect x="160" y="1030" width="460" height="80" rx="34" fill="#C9A07A"/>
  <rect x="190" y="1100" width="34" height="210" fill="#8F6A4A"/><rect x="560" y="1100" width="34" height="210" fill="#8F6A4A"/>
  <path d="M300 960 L660 960 Q720 966 720 1030 L712 1280 L620 1280 L616 1080 L300 1080 Z" fill="#4B5F73"/>
  <path d="M616 1270 L716 1270 Q790 1284 790 1310 L616 1310 Z" fill="#3A3F46"/>
  <path d="M270 650 Q280 580 380 570 L490 574 Q560 590 566 690 L570 1040 L262 1040 Z" fill="#94B7D0"/>
  <rect x="396" y="490" width="80" height="100" rx="30" fill="{SKIN_D}"/>
  <path d="M352 390 Q352 290 444 290 Q540 294 544 390 L560 430 Q564 444 544 446 L540 490 Q534 538 474 536 Q388 530 360 460 Z" fill="{SKIN}"/>
  <path d="M344 430 Q322 280 444 262 Q532 262 548 330 Q490 320 430 340 Q420 390 400 394 Q390 420 386 450 Z" fill="#C9CDD1"/>
  <ellipse cx="410" cy="420" rx="18" ry="28" fill="{SKIN_D}"/>
  <circle cx="508" cy="394" r="8" fill="{INK}"/>
  <path d="M500 486 Q518 492 534 484" fill="none" stroke="#9A5B45" stroke-width="6" stroke-linecap="round"/>
  {heart(420, 760, .42, an("beat", .9, s0, "infinite", "ease-out"))}
  <path d="M470 700 Q520 860 600 960 L760 964 Q800 966 800 990 Q800 1012 770 1012 L600 1012 Q540 1000 440 760 Z" fill="{SKIN}"/>
  <rect x="738" y="948" width="80" height="80" rx="18" fill="{BODY}" stroke="{EDGE}" stroke-width="5"/>
  <line x1="300" y1="760" x2="1000" y2="760" stroke="#2F7FB8" stroke-width="6" stroke-dasharray="18 14"/>
  {show("".join(f'<path d="M{850 + k * 34} {900 + k * 30} q24 40 0 80" fill="none" stroke="{BAD}" stroke-width="10" stroke-linecap="round" style="{an("blink", .6, s0 + k * .15, "infinite", "linear")}"/>' for k in range(2)), s0 + .3, s0 + 2.0)}
  {screen(640, 220, 1.3, ticker(["93", "97", "95", "96", "96"], 78, 118, 76, s0 + .5, t11 + 1.6, SPO) + show(f'<path d="M40 136 L260 136" stroke="{OK}" stroke-width="6"/>', t11 + 1.7), ticker(["78", "74", "75", "74"], 222, 118, 76, s0 + .5, t11 + 1.6, PR))}
</svg>
{lab("هم‌سطح قلب", 900, 700, s0 + .5)}
{lab("دست کمی پایین‌تر، بی‌حرکت", 600, 1380, s0 + 1.2, "ok")}
{lab("صبر تا عدد ثابت بشه", 830, 450, t11 + .3, "dark")}
</section>""")

    # ---------- 7. write it down ----------
    r0, r1 = S["trend"]
    rows = [("۸:۰۰", "۹۷", "۷۴"), ("۱۴:۰۰", "۹۶", "۷۸"), ("۲۰:۰۰", "۹۷", "۷۲")]
    rr = "".join(f'<g style="{an("fadein", .4, r0 + .6 + k * .7)}">{txt(a, 760, 640 + k * 130, 56, INK, 700)}{txt(b, 520, 640 + k * 130, 56, "#9A6B00", 900)}{txt(c, 300, 640 + k * 130, 56, "#0E7490", 900)}</g>' for k, (a, b, c) in enumerate(rows))
    out.append(f"""<section data-scene="trend"><svg viewBox="0 0 1080 1920">
  <rect x="140" y="300" width="800" height="900" rx="30" fill="#FFFDF6" stroke="#D9CFB8" stroke-width="6"/>
  {"".join(f'<line x1="180" y1="{560 + k * 130}" x2="900" y2="{560 + k * 130}" stroke="#E2D9C3" stroke-width="4"/>' for k in range(1, 5))}
  {txt("ساعت", 760, 500, 46, "#6B7280", 700)}{txt("اکسیژن٪", 520, 500, 46, "#6B7280", 700)}{txt("نبض", 300, 500, 46, "#6B7280", 700)}
  {rr}
  <g style="{an("write", 2.2, r0 + .4, "1", "ease-in-out")}"><path d="M0 0 L24 -10 L150 -200 L130 -214 L4 -24 Z" fill="#2F7FB8"/><path d="M0 0 L24 -10 L4 -24 Z" fill="{INK}"/></g>
</svg>
{lab("نمونه", 540, 1230, r0 + .3)}
{lab("برای پرستار یا پزشک", 540, 200, r0 + 1.0, "ok")}
</section>""")

    # ---------- 8. darker skin: the number can read high ----------
    k0, k1 = S["skin"]
    out.append(f"""<section data-scene="skin"><svg viewBox="0 0 1080 1920">
  {finger(-260, 560, .78)}{clip(130, 560, .78, "", "", screen(130, -300, .9, txt("96", 78, 118, 76, SPO), txt("72", 222, 118, 76, PR)))}
  {finger(-260, 1100, .78, DARK, DARK_D, DARK_N)}{clip(130, 1100, .78, "", "", screen(130, -300, .9, txt("96", 78, 118, 76, SPO), txt("72", 222, 118, 76, PR)))}
  {show(f'<g style="{an("bob", 1.0, k0 + 1.2, "infinite", "ease-in-out")}"><path d="M800 1080 L800 900 M760 940 L800 896 L840 940" fill="none" stroke="{BAD}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></g>', k0 + 1.0)}
</svg>
{lab("ممکنه بالاتر از واقعی", 800, 1330, k0 + 1.4, "bad")}
{lab("حال بیمار رو هم ببینید", 540, 180, k0 + 2.2, "dark")}
</section>""")

    # ---------- 9. alarm ----------
    z0, z1 = S["alarm"]
    rws = "".join(f'<p style="font-weight:900; font-size:68px; color:{BAD}; line-height:1.7; {an("up", .4, z0 + .3 + k * .55)}">{s}</p>'
                  for k, s in enumerate(("لب یا ناخن کبود", "تنگی نفس", "درد سینه")))
    out.append(f"""<section data-scene="alarm">
<div style="position:absolute; left:90px; right:90px; top:250px; border:8px solid {BAD}; border-radius:40px; background:#FDECEC;
  padding:60px 40px; text-align:center; {an("pop", .5, z0 + .1)}">{rws}
  <p style="margin-top:40px; font-weight:900; font-size:240px; color:{BAD}; line-height:1.1; {an("pulse", .9, z0 + 1.8, "infinite", "ease-in-out")}">۱۱۵</p>
  <p style="margin-top:20px; font-weight:700; font-size:50px; color:#7A271A;">حتی اگه عدد دستگاه خوبه</p>
</div></section>""")
    return STYLE + "".join(out)


STYLE = """<style>
@keyframes close { from { transform: translateY(-120px) rotate(-6deg); } to { transform: none; } }
@keyframes glow { 0%, 100% { opacity: .6; } 50% { opacity: 1; } }
@keyframes glowbig { 0%, 100% { transform: scale(.85); opacity: .6; } 50% { transform: scale(1.2); opacity: 1; } }
@keyframes dash { to { stroke-dashoffset: -76; } }
@keyframes dashd { to { stroke-dashoffset: -84; } }
@keyframes blink { 0%, 100% { opacity: .15; } 45% { opacity: 1; } }
@keyframes drift { from { transform: translateX(-40px); } to { transform: translateX(60px); } }
@keyframes draw { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
@keyframes swell { 0% { transform: scaleY(1); } 18% { transform: scaleY(1.35); } 100% { transform: scaleY(1); } }
@keyframes beat { 0% { transform: scale(1); } 18% { transform: scale(.82); } 45%, 100% { transform: scale(1); } }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes rise { 0%, 100% { transform: translateY(12px); opacity: .4; } 50% { transform: translateY(-22px); opacity: 1; } }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
@keyframes bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-18px); } }
@keyframes write { 0% { transform: translate(820px, 650px); } 33% { transform: translate(560px, 780px); } 66% { transform: translate(320px, 910px); } 100% { transform: translate(780px, 940px); } }
</style>"""
