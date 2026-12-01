"""Scenes for «توضیح کامل» ep.1: how an IV drip works, bag to vein.
Flat vector, real device colours. Called by scripts/reel_explain.py."""

SKIN, SKIN_D = "#E2AE8C", "#C98F6C"
PLASTIC, PL_EDGE = "rgba(226,238,246,.75)", "#8CA6BA"
FLUID, FLUID_D = "#CDE8F7", "#9CCBE8"
GREY = "#97A3AE"
RED_OK, RED_BAD = "#166534", "#B42318"


def an(name, dur, delay, it="1", ease="ease", fill="both"):
    return f"animation: {name} {dur:.3f}s {ease} {delay:.3f}s {it} {fill};"


def lab(text, x, y, t, cls="", dur=0.5, anchor="center", until=None):
    if until is not None:
        return f'<div style="{an("fadeout", .3, until)}">' + lab(text, x, y, t, cls, dur, anchor) + '</div>'
    tr = {"center": "translateX(-50%)", "right": "translateX(-100%)", "left": "none"}[anchor]
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; transform:{tr};">'
            f'<p class="lab {cls}" style="position:relative; {an("pop", dur, t)}">{text}</p></div>')


def drops(x, y0, y1, t0, t1, period, r=14):
    out, t = [], t0
    while t < t1:
        out.append(f'<circle cx="{x}" cy="{y0}" r="{r}" fill="{FLUID}" stroke="{FLUID_D}" stroke-width="3" '
                   f'style="--fall:{y1 - y0}px; {an("drop", period, t, ease="linear")}"/>')
        out.append(f'<ellipse cx="{x}" cy="{y1 + 4}" rx="{r * 2.4}" ry="{r * .6}" fill="none" stroke="{FLUID_D}" stroke-width="3" '
                   f'style="transform-box: fill-box; transform-origin: center; {an("ripple", period, t, ease="linear")}"/>')
        t += period
    return "".join(out)


def bag(x, y, s=1.0):
    """IV bag with hanger hole, blank label, port. (x, y) = top centre."""
    return f"""<g transform="translate({x} {y}) scale({s})">
  <rect x="-22" y="-28" width="44" height="40" rx="10" fill="{PLASTIC}" stroke="{PL_EDGE}" stroke-width="4"/>
  <circle cx="0" cy="-12" r="9" fill="#F7F5F0" stroke="{PL_EDGE}" stroke-width="3"/>
  <path d="M-130 30 Q-130 8 -108 8 L108 8 Q130 8 130 30 L130 330 Q130 380 80 395 L-80 395 Q-130 380 -130 330 Z" fill="{PLASTIC}" stroke="{PL_EDGE}" stroke-width="5"/>
  <path d="M-118 70 L118 70 L118 330 Q118 372 76 384 L-76 384 Q-118 372 -118 330 Z" fill="{FLUID}" opacity=".85"/>
  <rect x="-86" y="120" width="172" height="130" rx="10" fill="#fff" stroke="#D5DEE5" stroke-width="3"/>
  <rect x="-66" y="146" width="132" height="12" rx="6" fill="#C7D2DB"/><rect x="-66" y="176" width="96" height="10" rx="5" fill="#DCE3E9"/>
  <rect x="-66" y="202" width="112" height="10" rx="5" fill="#DCE3E9"/>
  <rect x="-16" y="393" width="32" height="44" rx="6" fill="#E7EEF3" stroke="{PL_EDGE}" stroke-width="4"/>
</g>"""


def chamber(x, y, s=1.0, level=0.5):
    """Drip chamber, (x, y) = top centre. Inner height 300 at s=1."""
    lv = 60 + 300 * (1 - level)
    return f"""<g transform="translate({x} {y}) scale({s})">
  <rect x="-34" y="0" width="68" height="52" rx="10" fill="#F1F4F7" stroke="{PL_EDGE}" stroke-width="4"/>
  <rect x="-56" y="44" width="112" height="330" rx="40" fill="{PLASTIC}" stroke="{PL_EDGE}" stroke-width="5"/>
  <path d="M-52 {lv} L52 {lv} L52 334 Q52 370 16 370 L-16 370 Q-52 370 -52 334 Z" fill="{FLUID}"/>
  <line x1="-52" y1="{lv}" x2="52" y2="{lv}" stroke="{FLUID_D}" stroke-width="4"/>
  <rect x="-8" y="48" width="16" height="44" rx="4" fill="#DDE6EC" stroke="{PL_EDGE}" stroke-width="3"/>
  <rect x="-12" y="370" width="24" height="30" rx="4" fill="#E7EEF3" stroke="{PL_EDGE}" stroke-width="3"/>
</g>"""


def tube(d, w=16):
    return (f'<path d="{d}" fill="none" stroke="{PL_EDGE}" stroke-width="{w + 6}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#E6F2F9" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def clamp_small(x, y):
    return f"""<g transform="translate({x} {y})">
  <rect x="-26" y="-50" width="52" height="100" rx="10" fill="#EEF4F8" stroke="#7E98AC" stroke-width="4"/>
  <circle cx="6" cy="-12" r="16" fill="#fff" stroke="#7E98AC" stroke-width="4"/>
</g>"""


def arm(x, y, s=1.0, swell_t=None, dur=0.0):
    """Forearm lying left->right, IV site with dressing and pink cannula hub. (x, y) = elbow side."""
    sw = ""
    if swell_t is not None:
        sw = (f'<ellipse cx="300" cy="62" rx="150" ry="80" fill="rgba(240,170,150,.55)" stroke="rgba(200,80,60,.45)" stroke-width="4" '
              f'style="transform-box: fill-box; transform-origin: center; {an("swell", 2.2, swell_t, "3", "ease-in-out")}"/>')
    return f"""<g transform="translate({x} {y}) scale({s})">
  <path d="M0 0 Q260 -30 560 -6 Q660 0 700 30 Q720 70 690 108 Q640 140 540 136 Q260 150 0 160 Z" fill="{SKIN}"/>
  <path d="M40 110 Q300 120 560 110" fill="none" stroke="{SKIN_D}" stroke-width="5" opacity=".35"/>
  <path d="M-60 -16 L40 -8 L40 168 L-60 176 Z" fill="#5F7F99"/>
  {sw}
  <rect x="226" y="16" width="160" height="96" rx="18" fill="rgba(255,255,255,.55)" stroke="#CBD7E0" stroke-width="4"/>
  <path d="M250 72 L330 58" stroke="#E9E4DF" stroke-width="10" stroke-linecap="round"/>
  <rect x="300" y="38" width="50" height="34" rx="6" fill="#F08DAE" stroke="#C2577D" stroke-width="3" transform="rotate(-10 325 55)"/>
</g>"""


def html(T):
    L, S = T["L"], T["scene"]
    out = [STYLE]

    # ---------- 1. overview: whole set, then zoom to the bag ----------
    s0, s1 = S["overview"]
    z = L[1][0]
    out.append(f"""<section data-scene="overview"><svg viewBox="0 0 1080 1920">
<g style="transform-origin: 470px 380px; {an("zoomin", 1.4, z, ease="ease-in-out")}">
  <line x1="300" y1="110" x2="300" y2="1420" stroke="{GREY}" stroke-width="14" stroke-linecap="round"/>
  <path d="M300 110 Q300 70 380 70 L470 70 L470 118" fill="none" stroke="{GREY}" stroke-width="10" stroke-linecap="round"/>
  <ellipse cx="300" cy="1430" rx="120" ry="20" fill="#D9DEE3"/>
  {bag(470, 150, 0.82)}
  {chamber(470, 520, 0.62, 0.5)}
  {drops(470, 584, 662, s0 + 0.3, s1, 1.0, 9)}
  {tube("M470 770 L470 1000 Q470 1180 640 1220 L760 1236")}
  {clamp_small(470, 900)}
  {arm(520, 1160, 0.85)}
</g>
</svg>
{lab("کیسهٔ سرم", 780, 300, z + 1.0, "dark")}
</section>""")

    # ---------- 2. gravity ----------
    g0, g1 = S["gravity"]
    chev = "".join(
        f'<path d="M500 0 L540 40 L580 0" fill="none" stroke="#2F7FB8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" '
        f'style="{an("chev", 1.2, g0 + 0.3 + k * 0.4, "infinite", "linear")}"/>' for k in range(3))
    out.append(f"""<section data-scene="gravity"><svg viewBox="0 0 1080 1920">
  <line x1="230" y1="60" x2="230" y2="1400" stroke="{GREY}" stroke-width="14" stroke-linecap="round"/>
  <path d="M230 60 Q230 30 300 30 L540 30 L540 96" fill="none" stroke="{GREY}" stroke-width="10" stroke-linecap="round"/>
  {bag(540, 128, 0.9)}
  {chamber(540, 528, 0.5, 0.5)}
  {tube("M540 730 L540 1400", 18)}
  <g transform="translate(0 820)">{chev}</g>
  <g style="{an("fadein", .5, L[2][0] + 1.6)}">
    <line x1="860" y1="150" x2="860" y2="1300" stroke="#9AA5B1" stroke-width="5" stroke-dasharray="14 14"/>
    <path d="M840 170 L860 140 L880 170 M840 1280 L860 1310 L880 1280" fill="none" stroke="#9AA5B1" stroke-width="5"/>
  </g>
</svg>
{lab("جاذبه", 700, 920, g0 + 0.6, "dark")}
{lab("ارتفاع کیسه رو جابه‌جا نکنید", 540, 1330, L[2][0] + (L[2][1] - L[2][0]) * 0.45, "bad")}
</section>""")

    # ---------- 3. drip chamber ----------
    c0, c1 = S["chamber"]
    t4, t5 = L[4][0], L[5][0]
    period = 1.0
    nums = []
    k, t = 1, t4 + 0.6 + period * 0.8   # numbers tick as each drop lands
    while t < t5 - 0.1 and k <= 12:
        nums.append(f'<text x="880" y="560" text-anchor="middle" font-size="96" font-weight="900" fill="#1B2430" '
                    f'style="{an("tick", period, t, ease="linear")}">{"۰۱۲۳۴۵۶۷۸۹"[k] if k < 10 else "۱" + "۰۱۲"[k - 10]}</text>')
        k += 1
        t += period
    out.append(f"""<section data-scene="chamber"><svg viewBox="0 0 1080 1920">
  {tube("M470 0 L470 150", 22)}
  {chamber(470, 140, 2.6, 0.5)}
  {drops(470, 375, 660, c0 + 0.4, c1, period, 26)}
  {tube("M470 1180 L470 1420", 22)}
  <g style="{an("fadein", .4, t4 + 0.2)}"><g style="{an("fadeout", .3, t5 - 0.2)}">
    <circle cx="880" cy="520" r="120" fill="#fff" stroke="#1B2430" stroke-width="8"/>
    <rect x="860" y="380" width="40" height="22" rx="6" fill="#1B2430"/>
    <line x1="880" y1="520" x2="880" y2="430" stroke="#2F7FB8" stroke-width="8" stroke-linecap="round"
      style="transform-origin: 880px 520px; {an("spin", 4.0, t4 + 0.2, "infinite", "linear")}"/>
  </g></g>
  <g style="{an("fadeout", .3, t5 - 0.25)}">{''.join(nums)}</g>
  <g style="{an("fadein", .5, t5 + 0.3)}">
    <rect x="320" y="640" width="300" height="420" rx="30" fill="none" stroke="#166534" stroke-width="8" stroke-dasharray="22 14"/>
    <rect x="320" y="400" width="300" height="230" rx="30" fill="none" stroke="#9AA5B1" stroke-width="6" stroke-dasharray="10 12"/>
  </g>
</svg>
{lab("قطره‌شمار", 230, 300, c0 + 0.8, "dark")}
{lab("قطره در دقیقه", 880, 690, t4 + 0.6, until=t5 - 0.2)}
{lab("هوا بالا می‌مونه", 800, 470, t5 + 0.8)}
{lab("تا نیمه مایع", 800, 820, t5 + 1.3, "ok")}
</section>""")

    # ---------- 4. roller clamp ----------
    k0, k1 = S["clamp"]
    t7, t8 = L[7][0], L[8][0]
    move = t7 + 0.4
    out.append(f"""<section data-scene="clamp"><svg viewBox="0 0 1080 1920">
  {tube("M540 0 L540 1420", 40)}
  <rect x="508" y="540" width="64" height="320" fill="#F3F7FA"/>
  <g style="transform-origin: 540px 700px; {an("pinch", 2.2, move, ease="ease-in-out")}">
    <rect x="522" y="540" width="36" height="320" fill="{FLUID_D}"/>
  </g>
  <rect x="514" y="540" width="8" height="320" fill="#6B8396" style="{an("wallL", 2.2, move, ease="ease-in-out")}"/>
  <rect x="558" y="540" width="8" height="320" fill="#6B8396" style="{an("wallR", 2.2, move, ease="ease-in-out")}"/>
  <path d="M410 330 Q410 290 450 290 L660 290 Q700 290 700 330 L700 1070 Q700 1110 660 1110 L450 1110 Q410 1110 410 1070 Z"
    fill="rgba(238,244,248,.45)" stroke="#7E98AC" stroke-width="7"/>
  <line x1="640" y1="360" x2="600" y2="1040" stroke="#B7C6D2" stroke-width="16" stroke-linecap="round"/>
  <g style="{an("roll", 2.2, move, ease="ease-in-out")}">
    <g transform="translate(640 420)">
      <circle r="70" fill="#FFFFFF" stroke="#6B8396" stroke-width="7"/>
      <g style="{an("spin", 2.2, move, ease="ease-in-out")}">
        {''.join(f'<line x1="0" y1="-58" x2="0" y2="-70" stroke="#6B8396" stroke-width="6" transform="rotate({a})"/>' for a in range(0, 360, 20))}
        <circle r="14" fill="#DDE6EC"/>
      </g>
    </g>
  </g>
  <g transform="translate(860 170)">{chamber(0, 0, 0.55, 0.5)}</g>
  {drops(860, 226, 323, k0 + 0.2, move + 1.0, 0.55, 8)}
  {drops(860, 226, 323, move + 1.0, k1, 1.6, 8)}
</svg>
{lab("پیچ غلتکی", 230, 600, k0 + 0.5, "dark")}
{lab("تنگ‌تر ← قطره‌ها کندتر", 540, 1180, move + 1.5)}
{lab("فقط پرستار، طبق دستور پزشک", 540, 1300, t8 + 0.3, "ok")}
</section>""")

    # ---------- 5. vein cross-section ----------
    v0, v1 = S["vein"]
    t10, t11 = L[10][0], L[11][0]
    rbc = "".join(
        f'<g style="{an("flow", 6.0, v0 - (k * 0.75), "infinite", "linear")}"><ellipse cx="{-60 + (k % 3) * 20}" cy="{860 + (k * 47) % 190}" rx="34" ry="20" '
        f'fill="#C7303A" stroke="#8E1A22" stroke-width="3"/></g>' for k in range(16))
    fluid = "".join(
        f'<g style="{an("mix", 3.0, t11 + 0.2 + k * 0.35, "infinite", "linear")}"><circle cx="905" cy="{912 + (k % 4) * 12}" r="{9 + k % 3 * 3}" fill="#DDF0FB" stroke="#8EC3E3" stroke-width="2"/></g>'
        for k in range(8))
    cath = "M-250 240 L900 915"
    out.append(f"""<section data-scene="vein"><svg viewBox="0 0 1080 1920">
  <rect x="-10" y="0" width="1100" height="420" fill="#F4F2EE"/>
  <rect x="-10" y="420" width="1100" height="60" fill="#F1C9AE"/>
  <rect x="-10" y="480" width="1100" height="200" fill="#E9AC8F"/>
  <rect x="-10" y="680" width="1100" height="110" fill="#F5DD9B"/>
  {''.join(f'<circle cx="{40 + i * 90 + (i % 2) * 30}" cy="{715 + (i % 3) * 25}" r="{22 + i % 3 * 6}" fill="none" stroke="#E5C474" stroke-width="3"/>' for i in range(12))}
  <rect x="-10" y="790" width="1100" height="16" fill="#7E1219"/>
  <rect x="-10" y="806" width="1100" height="234" fill="#A3202A"/>
  <rect x="-10" y="1040" width="1100" height="16" fill="#7E1219"/>
  <clipPath id="vclip"><rect x="-10" y="806" width="1100" height="234"/></clipPath>
  <g clip-path="url(#vclip)">{rbc}{fluid}</g>
  <rect x="-10" y="1056" width="1100" height="380" fill="#B9635A"/>
  {''.join(f'<line x1="-10" y1="{1090 + i * 40}" x2="1090" y2="{1080 + i * 40}" stroke="#A4554D" stroke-width="4"/>' for i in range(8))}
  <path d="{cath}" stroke="#BFC4C9" stroke-width="34" stroke-linecap="round"/>
  <path d="{cath}" stroke="#F5F6F7" stroke-width="26" stroke-linecap="round"/>
  <g style="{an("withdraw", 2.4, t10 + 0.5, ease="ease-in")}">
    <path d="M-250 240 L930 933" stroke="#7D8891" stroke-width="9"/>
    <path d="M915 920 L945 942 L922 948 Z" fill="#7D8891"/>
  </g>
</svg>
{lab("پوست", 150, 445, v0 + 0.4)}
{lab("رگ", 160, 905, v0 + 0.7, "dark")}
{lab("لولهٔ پلاستیکی نرم", 700, 600, v0 + 1.2)}
{lab("سوزن بیرون اومد", 360, 270, t10 + 2.4, "ok")}
{lab("با خون قاطی می‌شه", 640, 1140, t11 + 0.8)}
</section>""")

    # ---------- 6. warning signs at the site ----------
    w0, w1 = S["warning"]
    d = L[12][1] - L[12][0]
    out.append(f"""<section data-scene="warning"><svg viewBox="0 0 1080 1920">
  {tube("M600 120 Q560 420 470 560", 16)}
  {arm(60, 520, 1.45, swell_t=w0 + 0.3)}
</svg>
{lab("ورم", 280, 300, L[12][0] + d * 0.12, "bad")}
{lab("سردی یا قرمزی", 560, 300, L[12][0] + d * 0.25, "bad")}
{lab("درد", 830, 300, L[12][0] + d * 0.38, "bad")}
{lab("✋ به پیچ دست نزنید", 540, 1060, L[12][0] + d * 0.55, "dark")}
{lab("همون لحظه به پرستار بگید", 540, 1180, L[12][0] + d * 0.75, "ok")}
</section>""")

    # ---------- 7. alarm ----------
    a0, a1 = S["alarm"]
    out.append(f"""<section data-scene="alarm">
<div style="position:absolute; left:90px; right:90px; top:300px; border:8px solid {RED_BAD}; border-radius:40px; background:#FDECEC;
  padding:60px 40px; text-align:center; {an("pop", .6, a0 + 0.2)}">
  <p style="font-weight:900; font-size:66px; color:{RED_BAD}; line-height:1.5;">تنگی نفس · خارش · کهیر</p>
  <p style="margin-top:40px; font-weight:900; font-size:220px; color:{RED_BAD}; line-height:1; {an("pulse", 1.0, a0 + 1.4, "infinite", "ease-in-out")}">۱۱۵</p>
  <p style="margin-top:30px; font-weight:700; font-size:50px; color:#7A271A;">فوراً تماس بگیرید</p>
</div>
</section>""")
    return "".join(out)


STYLE = """<style>
@keyframes drop { 0% { opacity: 0; transform: translateY(0) scale(.3); } 10% { opacity: 1; transform: translateY(0) scale(1); }
  45% { transform: translateY(0) scale(1, 1.1); } 80% { opacity: 1; transform: translateY(var(--fall)); } 81%, 100% { opacity: 0; transform: translateY(var(--fall)); } }
@keyframes ripple { 0%, 79% { opacity: 0; transform: scale(.3); } 83% { opacity: .9; } 100% { opacity: 0; transform: scale(1.1); } }
@keyframes zoomin { from { transform: scale(1); } to { transform: scale(1.75); } }
@keyframes chev { 0% { opacity: 0; transform: translateY(0); } 20% { opacity: 1; } 80% { opacity: 1; } 100% { opacity: 0; transform: translateY(360px); } }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes tick { 0% { opacity: 0; transform: scale(.7); } 12% { opacity: 1; transform: scale(1); } 92% { opacity: 1; } 100% { opacity: 0; } }
@keyframes roll { from { transform: translate(0, 0); } to { transform: translate(-30px, 520px); } }
@keyframes wallL { to { transform: translateX(12px); } }
@keyframes wallR { to { transform: translateX(-12px); } }
@keyframes pinch { from { transform: scaleX(1); } to { transform: scaleX(.3); } }
@keyframes flow { from { transform: translateX(-80px); } to { transform: translateX(1200px); } }
@keyframes mix { 0% { opacity: 0; transform: translate(0, 0); } 15% { opacity: 1; } 100% { opacity: 0; transform: translate(260px, 30px); } }
@keyframes withdraw { from { transform: translate(0, 0); opacity: 1; } 90% { opacity: 1; } to { transform: translate(-1300px, -760px); opacity: 0; } }
@keyframes swell { 0%, 100% { transform: scale(.85); opacity: .6; } 50% { transform: scale(1.08); opacity: 1; } }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
</style>"""
