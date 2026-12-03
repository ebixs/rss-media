"""YouTube Short ep.1: why not to rinse with water after brushing (NHS guidance)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from kits import dental as D  # noqa: E402
from kits.dental import an  # noqa: E402


def lab(text, x, y, t, cls="", until=None):
    inner = (f'<div style="position:absolute; left:{x}px; top:{y}px; transform:translateX(-50%);">'
             f'<p class="lab {cls}" style="position:relative; {an("pop", .5, t)}">{text}</p></div>')
    return f'<div style="{an("fadeout", .3, until)}">{inner}</div>' if until is not None else inner


def sec(sid, svg, html=""):
    return f'<section data-scene="{sid}"><svg viewBox="0 0 1080 1920">{svg}</svg>{html}</section>'


def html(T):
    L, S = T["L"], T["scene"]
    out = [D.KEYFRAMES]

    # 1. sink: brush, paste, glass of water with a question
    s0, _ = S["sink"]
    out.append(sec("sink", f"""
  <rect x="0" y="0" width="1080" height="760" fill="#DDEFF1"/>
  {''.join(f'<rect x="{i * 135}" y="0" width="133" height="133" fill="none" stroke="#C7E2E5" stroke-width="3" transform="translate(0 {j * 135})"/>' for i in range(8) for j in range(6))}
  <rect x="0" y="760" width="1080" height="70" fill="#CFE1E4"/>
  <path d="M120 830 L960 830 L900 1100 Q890 1140 850 1140 L230 1140 Q190 1140 180 1100 Z" fill="#FFFFFF" stroke="#B9C7CC" stroke-width="6"/>
  <ellipse cx="540" cy="900" rx="300" ry="40" fill="#EEF5F6"/>
  <rect x="510" y="690" width="60" height="110" rx="14" fill="#C9D3D9"/><path d="M540 700 L540 640 Q540 620 600 620 L660 620" stroke="#C9D3D9" stroke-width="28" fill="none" stroke-linecap="round"/>
  {D.glass_of_water(820, 640, 1.0)}
  {D.toothbrush(340, 560, 1.1, -20)}
  {D.paste_tube(330, 720, 0.8, "")}
  <g style="{an("pop", .6, s0 + 1.4)}"><g transform="translate(820 400)"><circle r="70" fill="#FFFFFF" stroke="#1B2430" stroke-width="6"/><text y="34" text-anchor="middle" font-size="100" font-weight="900" fill="#B42318" font-family="Vazirmatn, sans-serif">؟</text></g></g>
"""))

    # 2. plaque: tooth with plaque film and bacteria eating sugar
    p0, _ = S["plaque"]
    t3 = L[3][0]
    bact = "".join(D.bacterium(340 + (i * 67) % 400, 560 + (i * 37) % 70, 15, p0 + i * 0.2) for i in range(7))
    out.append(sec("plaque", f"""
  {D.gum_band(860, 1080, 560)}
  {D.tooth_front(540, 870, 2.6, plaque=False)}
  <g style="{an("fadein", 1.2, p0 + 0.6)}"><path d="M372 760 Q540 830 708 760 L700 820 Q690 870 640 870 L440 870 Q390 870 380 820 Z" fill="{D.PLAQUE}" opacity=".8"/></g>
  <g style="{an("fadein", .6, p0 + 1.0)}">{bact}</g>
  <g style="{an("fadein", .5, t3)}">{D.sugar_cube(220, 360, 1.3)}{D.sugar_cube(860, 330, 1.1)}</g>
""", lab("پلاک", 540, 1180, p0 + 1.4, "dark") + lab("قند ← اسید", 540, 230, t3 + 0.6)))

    # 3. acid: magnifier on enamel, acid drops dissolve the surface; then decay progression
    a0, _ = S["acid"]
    t5 = L[5][0]
    drops = "".join(D.acid_drop(-120 + k * 60, -230, a0 + 0.3 + k * 0.25, 120, 1.4) for k in range(5))
    pores = "".join(f'<circle cx="{-150 + (k * 47) % 300}" cy="{-90 + (k * 23) % 40}" r="{6 + k % 3 * 3}" fill="#D9CFBA" style="{an("fadein", 1.0, a0 + 1.2 + k * 0.15)}"/>' for k in range(10))
    inner = f"""<rect x="-300" y="-300" width="600" height="600" fill="#FFF7E8"/>
      <rect x="-300" y="-110" width="600" height="420" fill="{D.ENAMEL}"/><rect x="-300" y="80" width="600" height="300" fill="{D.DENTIN}"/>
      <line x1="-300" y1="-110" x2="300" y2="-110" stroke="{D.ENAMEL_EDGE}" stroke-width="6"/>{pores}{drops}"""
    out.append(sec("acid", f"""
  <g style="{an("fadeout", .4, t5 - 0.2)}">{D.lens(540, 620, 330, inner, a0 + 0.1, "lens-acid")}</g>
  <g style="{an("fadein", .5, t5)}">
    {D.tooth_section(250, 640, 0.62, 1)}{D.tooth_section(540, 640, 0.62, 2)}{D.tooth_section(830, 640, 0.62, 3)}
  </g>
""", lab("مینا", 540, 230, a0 + 0.8, "dark", until=t5 - 0.2) + lab("اسید", 820, 330, a0 + 1.2, "bad", until=t5 - 0.2)
        + lab("لکهٔ سفید", 250, 1110, t5 + 0.5) + lab("حفره در مینا", 540, 1110, t5 + 1.1) + lab("پوسیدگی عمیق", 830, 1110, t5 + 1.7, "bad")))

    # 4. fluoride: F particles land on the enamel and form a shield; toothpaste label
    f0, _ = S["fluoride"]
    t7 = L[7][0]
    fl = "".join(D.fluoride(300 + k * 70, 560 + (k % 2) * 30, f0 + 0.3 + k * 0.18) for k in range(7))
    out.append(sec("fluoride", f"""
  <g style="{an("fadeout", .4, t7 - 0.1)}">
    {D.gum_band(860, 1080, 560)}
    {D.tooth_front(540, 870, 2.6)}
    {fl}
    <path d="M360 560 Q540 470 720 560" fill="none" stroke="{D.FLUOR}" stroke-width="18" stroke-linecap="round" style="{an("glow", 1.6, f0 + 1.8, "infinite", "ease-in-out")}"/>
  </g>
  <g style="{an("pop", .6, t7 + 0.1)}">{D.paste_tube(560, 650, 1.6)}</g>
""", lab("فلوراید", 540, 280, f0 + 0.9, "dark", until=t7 - 0.1) + lab("دست‌کم ۱۳۵۰ ppm برای بزرگسال‌ها", 540, 900, t7 + 0.8, "ok")))

    # 5. spit, don't rinse: fluoride glow stays; water washes it away (crossed)
    sp0, _ = S["spit"]
    t9 = L[9][0]
    wash = "".join(f'<circle cx="{380 + k * 55}" cy="430" r="{12 + k % 3 * 4}" fill="{D.WATER}" stroke="{D.WATER_D}" stroke-width="3" style="{an("wash", 1.4, t9 + 0.2 + k * 0.12, "infinite", "ease-in")}"/>' for k in range(7))
    out.append(sec("spit", f"""
  {D.gum_band(860, 1080, 560)}
  {D.tooth_front(540, 870, 2.6)}
  <path d="M360 560 Q540 470 720 560" fill="none" stroke="{D.FLUOR}" stroke-width="18" stroke-linecap="round" style="{an("glow", 1.6, sp0, "infinite", "ease-in-out")}"/>
  <g style="{an("fadein", .4, t9)}"><g style="{an("dissolve", 2.5, t9 + 0.3)}"><path d="M360 560 Q540 470 720 560" fill="none" stroke="{D.FLUOR_D}" stroke-width="22" stroke-linecap="round"/></g>{wash}</g>
  <g style="{an("pop", .5, sp0 + 0.6)}">{D.glass_of_water(880, 300, 0.7)}{D.badge(950, 200, False, 0.9)}</g>
""", lab("تف کنید ✓", 250, 230, sp0 + 1.4, "ok") + lab("آب نکشید", 540, 1180, sp0 + 2.2, "bad")))

    # 6. mouthwash: not right after brushing; after lunch; 30 minutes
    m0, _ = S["mouthwash"]
    t11 = L[11][0]
    out.append(sec("mouthwash", f"""
  {D.mouthwash(300, 600, 1.4)}
  <g style="{an("pop", .5, m0 + 0.8)}">{D.clock(780, 470, 1.1, None, 1, 30)}</g>
  <g style="{an("fadein", .4, t11)}">{D.timer_ring(780, 900, t11 + 0.2, 3.2, "۳۰ دقیقه", 1.0, "#3FA7A0")}</g>
""", lab("نه درست بعد از مسواک", 300, 230, m0 + 0.4, "bad") + lab("مثلاً بعد از ناهار", 780, 260, m0 + 1.4, "ok")
        + lab("بعد از دهان‌شویهٔ فلورایددار: خوردن و نوشیدن نه", 540, 1180, t11 + 0.8)))

    # 7. routine: twice a day, 2 minutes, night matters most
    r0, _ = S["routine"]
    t13 = L[13][0]
    out.append(sec("routine", f"""
  {D.timer_ring(330, 560, r0 + 0.5, 3.0, "۲ دقیقه", 1.4)}
  <g style="{an("pop", .5, r0 + 0.3)}"><text x="790" y="620" text-anchor="middle" font-size="220" font-weight="900" fill="#1B2430" font-family="Vazirmatn, sans-serif">۲×</text></g>
  <g style="{an("pop", .6, t13)}">
    <rect x="160" y="860" width="760" height="380" rx="40" fill="#1E2A44"/>
    {''.join(f'<circle cx="{220 + (k * 97) % 680}" cy="{900 + (k * 53) % 300}" r="{3 + k % 3}" fill="#FFFFFF" opacity=".8"/>' for k in range(16))}
    {D.moon(700, 1000, 1.0)}
    {D.toothbrush(420, 1090, 0.9, -10)}
  </g>
""", lab("روزی دو بار", 790, 330, r0 + 0.6, "dark") + lab("مسواک شب، از همه مهم‌تر", 540, 1300, t13 + 0.8, "ok")))

    # 8. surfaces: outer, inner, chewing highlighted in turn
    u0, u1 = S["surfaces"]
    step = max(1.2, (L[14][1] - L[14][0]) / 3.2)
    hl = ""
    for k, d in enumerate(["M368 700 L368 880 L400 880 L400 700 Z", "M680 700 L680 880 L712 880 L712 700 Z", "M380 560 Q540 470 700 560 L700 600 Q540 520 380 600 Z"]):
        hl += f'<path d="{d}" fill="#FFD84D" style="{an("hl", step, L[14][0] + 0.3 + k * step)}"/>'
    out.append(sec("surfaces", f"""
  {D.gum_band(900, 1080, 520)}
  {D.tooth_front(540, 910, 2.7)}
  {hl}
  {D.toothbrush(860, 640, 0.8, 200)}
""", lab("بیرونی", 220, 760, L[14][0] + 0.3) + lab("داخلی", 860, 860, L[14][0] + 0.3 + step) + lab("سطح جویدنی", 540, 300, L[14][0] + 0.3 + 2 * step)))

    # 9. manual vs electric, small head, soft/medium bristles
    b0, _ = S["brushes"]
    t16 = L[16][0]
    out.append(sec("brushes", f"""
  <g style="{an("fadeout", .4, t16 - 0.1)}">
    {D.toothbrush(560, 420, 1.3, 0)}{D.electric_brush(560, 820, 1.3, 0)}
    <text x="540" y="660" text-anchor="middle" font-size="140" font-weight="900" fill="#2F7FB8" font-family="sans-serif">=</text>
  </g>
  <g style="{an("pop", .6, t16)}">{D.toothbrush(470, 650, 2.2, 0)}</g>
""", lab("هر دو خوب", 540, 1100, b0 + 1.2, "ok", until=t16 - 0.1) + lab("سر کوچیک · موی نرم یا متوسط", 540, 1000, t16 + 0.7, "dark")))

    # 10. floss: between two teeth, C shape, up and down
    fl0, _ = S["floss"]
    t18 = L[18][0]
    out.append(sec("floss", f"""
  {D.gum_band(980, 1080, 440)}
  {D.tooth_front(370, 990, 2.3)}{D.tooth_front(710, 990, 2.3)}
  <g style="{an("fadein", .4, t18)}"><g style="{an("flossv", 1.6, t18 + 0.4, "infinite", "ease-in-out")}">
    <path d="M300 700 Q520 700 540 760 Q560 700 780 700" fill="none" stroke="#FFFFFF" stroke-width="10"/>
    <path d="M540 640 Q470 720 540 880" fill="none" stroke="#3FA7A0" stroke-width="8"/>
  </g></g>
  <g style="{an("pop", .5, fl0 + 1.2)}">{D.interdental_brush(540, 420, 1.4, 0)}</g>
""", lab("لای دندون‌ها", 540, 280, fl0 + 0.6, "dark") + lab("نخ دندون قبل از مسواک", 540, 1240, t18 + 0.6, "ok")
        + lab("مثل حرف C", 820, 560, t18 + 2.4)))

    # 11. toothpick: wooden one crossed, gum hurt
    tp0, _ = S["toothpick"]
    out.append(sec("toothpick", f"""
  {D.gum_band(860, 1080, 560)}
  {D.tooth_front(390, 870, 2.2)}{D.tooth_front(690, 870, 2.2)}
  {D.toothpick(560, 640, 1.6, -25)}
  <circle cx="540" cy="880" r="50" fill="#D9363E" opacity=".45" style="{an("pulse", 1.0, tp0 + 0.8, "infinite", "ease-in-out")}"/>
  <g style="{an("pop", .5, tp0 + 0.5)}">{D.badge(860, 360, False, 1.4)}</g>
""", lab("خلال چوبی نه", 540, 230, tp0 + 0.4, "bad")))

    # 12. summary checklist + see a dentist
    su0, _ = S["summary"]
    t21 = L[21][0]
    items = ["روزی ۲ بار، ۲ دقیقه", "خمیر فلورایددار", "تف کنید، آب نکشید", "نخ دندون هر روز"]
    rows = "".join(
        f'<div style="display:flex; align-items:center; gap:24px; margin:22px 0; {an("pop", .5, su0 + 0.4 + k * 0.5)}">'
        f'<span style="display:inline-flex; width:72px; height:72px; border-radius:50%; background:#166534; color:#fff; font-size:46px; font-weight:900; align-items:center; justify-content:center;">✓</span>'
        f'<span style="font-size:58px; font-weight:900; color:#1B2430;">{t}</span></div>' for k, t in enumerate(items))
    out.append(f"""<section data-scene="summary">
<div style="position:absolute; left:110px; right:110px; top:200px; {an("fadeout", .4, t21 - 0.1)}">{rows}</div>
<div style="position:absolute; left:90px; right:90px; top:300px; border:8px solid #B42318; border-radius:40px; background:#FDECEC; padding:56px 40px; text-align:center; {an("pop", .6, t21 + 0.1)}">
  <p style="font-weight:900; font-size:62px; color:#B42318; line-height:1.5;">خون‌ریزی لثه · درد دندان</p>
  <p style="margin-top:28px; font-weight:700; font-size:52px; color:#7A271A;">به دندانپزشک سر بزنید</p>
</div></section>""")
    return "".join(out)
