"""Reusable flat-vector SVG pieces for dental / oral-health explainer videos.
Real colours (enamel, dentin, pulp, gum, bone), no brand colours. Every function
returns an SVG fragment; place it with x, y (its anchor) and s (scale).

Animation helpers use the same CSS keyframes as the episode (an(), see below);
an episode's scenes.py adds KEYFRAMES once to its output.
"""

ENAMEL, ENAMEL_EDGE = "#F7F4EC", "#BDB5A3"
DENTIN = "#EBD7A4"
PULP, PULP_D = "#E58B8B", "#C25E5E"
GUM, GUM_D = "#EE9AA2", "#C96A75"
BONE, BONE_D = "#E3D6BF", "#C9B79A"
PLAQUE = "#E3CF72"
BACT, BACT_D = "#86B85A", "#5C8A3A"
ACID = "#F08A3C"
FLUOR, FLUOR_D = "#6FB7E8", "#2F7FB8"
WATER, WATER_D = "#CFE8F7", "#8EC3E3"
INK = "#1B2430"
GREY = "#97A3AE"
OK, BAD = "#166534", "#B42318"


def an(name, dur, delay, it="1", ease="ease", fill="both"):
    return f"animation: {name} {dur:.3f}s {ease} {delay:.3f}s {it} {fill};"


def g(x, y, s, body, style=""):
    st = f' style="{style}"' if style else ""
    return f'<g transform="translate({x} {y}) scale({s})"{st}>{body}</g>'


# ---------- teeth ----------
CROWN = "M-70 -110 Q-90 -150 -60 -170 Q-30 -185 0 -165 Q30 -185 60 -170 Q90 -150 70 -110 L64 -20 Q60 0 40 0 L-40 0 Q-60 0 -64 -20 Z"


def tooth_front(x, y, s=1.0, plaque=False, shine=True):
    """Front view of one molar crown + two roots; (x, y) = gum line centre."""
    body = f"""
  <path d="M-46 0 Q-56 90 -40 170 Q-30 190 -20 170 Q-12 100 0 60 Q12 100 20 170 Q30 190 40 170 Q56 90 46 0 Z" fill="{DENTIN}" stroke="{ENAMEL_EDGE}" stroke-width="4"/>
  <path d="{CROWN}" fill="{ENAMEL}" stroke="{ENAMEL_EDGE}" stroke-width="5"/>
  {f'<path d="M-50 -130 Q-55 -155 -38 -160" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".9"/>' if shine else ""}
  {f'<path d="M-64 -40 Q0 -10 64 -40 L62 -20 Q58 0 40 0 L-40 0 Q-58 0 -62 -20 Z" fill="{PLAQUE}" opacity=".75"/>' if plaque else ""}"""
    return g(x, y, s, body)


def gum_band(y, w=1080, h=90):
    return f'<path d="M-20 {y} Q{w/4} {y-26} {w/2} {y} T{w+20} {y} L{w+20} {y+h} L-20 {y+h} Z" fill="{GUM}" stroke="{GUM_D}" stroke-width="4"/>'


def tooth_section(x, y, s=1.0, decay=0, ids=""):
    """Cross-section of a molar in its socket: enamel, dentin, pulp + nerve, gum, bone.
    (x, y) = top of crown centre. decay 0..3 = healthy, white spot, enamel cavity, into dentin."""
    holes = ""
    if decay >= 1:
        holes += f'<ellipse cx="-38" cy="18" rx="18" ry="10" fill="#FFFFFF" opacity=".95" stroke="#E6E0D0"/>'
    if decay >= 2:
        holes += f'<path d="M-58 6 Q-40 40 -20 8 Z" fill="#6B4F2A"/>'
    if decay >= 3:
        holes += f'<path d="M-60 4 Q-40 90 -14 6 Z" fill="#5A3E1E"/>'
    body = f"""
  <rect x="-260" y="170" width="520" height="430" fill="{BONE}"/>
  {''.join(f'<circle cx="{-230 + (i * 53) % 460}" cy="{230 + (i * 71) % 340}" r="{8 + i % 3 * 4}" fill="none" stroke="{BONE_D}" stroke-width="3"/>' for i in range(18))}
  <path d="M-260 130 Q-160 110 -95 150 L-80 200 L80 200 L95 150 Q160 110 260 130 L260 220 L-260 220 Z" fill="{GUM}" stroke="{GUM_D}" stroke-width="4"/>
  <path d="M-92 60 L-80 330 Q-70 520 -40 540 Q-20 520 -18 360 Q0 330 18 360 Q20 520 40 540 Q70 520 80 330 L92 60 Z" fill="{DENTIN}" stroke="{ENAMEL_EDGE}" stroke-width="5"/>
  <path d="M-40 80 Q-44 200 -40 300 Q-36 430 -30 520 M40 80 Q44 200 40 300 Q36 430 30 520" stroke="none"/>
  <path d="M-36 90 Q-50 160 -42 260 Q-38 400 -32 520 L-26 520 Q-26 330 0 300 Q26 330 26 520 L32 520 Q38 400 42 260 Q50 160 36 90 Q0 70 -36 90 Z" fill="{PULP}" stroke="{PULP_D}" stroke-width="3"/>
  <path d="M-29 520 Q-30 600 -40 640 M29 520 Q30 600 40 640" stroke="#F2C230" stroke-width="5" fill="none"/>
  <path d="M-110 70 Q-125 -10 -95 -40 Q-60 -70 -30 -40 Q0 -70 30 -40 Q60 -70 95 -40 Q125 -10 110 70 L92 62 Q100 -5 80 -22 Q55 -42 30 -20 Q0 -44 -30 -20 Q-55 -42 -80 -22 Q-100 -5 -92 62 Z" fill="{ENAMEL}" stroke="{ENAMEL_EDGE}" stroke-width="5"/>
  <path d="M-92 62 Q-100 -5 -80 -22 Q-55 -42 -30 -20 Q0 -44 30 -20 Q55 -42 80 -22 Q100 -5 92 62 Z" fill="{DENTIN}"/>
  <g transform="translate(-50 -40)">{holes}</g>"""
    return g(x, y, s, body)


def smile(x, y, s=1.0):
    """Front view of upper and lower front teeth with gums, (x, y) = centre."""
    up = "".join(f'<rect x="{-300 + i * 75}" y="-130" width="70" height="{120 - abs(i - 3.5) * 8}" rx="22" fill="{ENAMEL}" stroke="{ENAMEL_EDGE}" stroke-width="4"/>' for i in range(8))
    lo = "".join(f'<rect x="{-290 + i * 72}" y="{10 + abs(i - 3.5) * 6}" width="68" height="{100 - abs(i - 3.5) * 8}" rx="20" fill="{ENAMEL}" stroke="{ENAMEL_EDGE}" stroke-width="4"/>' for i in range(8))
    body = f"""
  <path d="M-340 -150 Q0 -230 340 -150 L330 -110 Q0 -170 -330 -110 Z" fill="{GUM}" stroke="{GUM_D}" stroke-width="4"/>
  <path d="M-330 130 Q0 200 330 130 L320 100 Q0 150 -320 100 Z" fill="{GUM}" stroke="{GUM_D}" stroke-width="4"/>
  {up}{lo}"""
    return g(x, y, s, body)


# ---------- microbes, sugar, acid, fluoride ----------
def bacterium(x, y, r=16, t=0.0, dur=1.6):
    return (f'<g transform="translate({x} {y})"><g style="{an("wiggle", dur, t, "infinite", "ease-in-out")}">'
            f'<ellipse rx="{r * 1.6}" ry="{r}" fill="{BACT}" stroke="{BACT_D}" stroke-width="3"/>'
            f'<circle cx="{-r * .5}" cy="{-r * .2}" r="{r * .22}" fill="{BACT_D}"/><circle cx="{r * .4}" cy="{r * .25}" r="{r * .18}" fill="{BACT_D}"/>'
            f'</g></g>')


def sugar_cube(x, y, s=1.0):
    return g(x, y, s, '<path d="M-40 -20 L0 -40 L40 -20 L40 30 L0 50 L-40 30 Z" fill="#FFFFFF" stroke="#C9CFD6" stroke-width="4"/>'
             '<path d="M-40 -20 L0 0 L40 -20 M0 0 L0 50" stroke="#C9CFD6" stroke-width="4" fill="none"/>')


def acid_drop(x, y, t, fall=120, dur=1.4, it="infinite"):
    return (f'<path d="M{x} {y} q-12 20 0 30 q12 -10 0 -30 Z" fill="{ACID}" '
            f'style="--fall:{fall}px; {an("acidfall", dur, t, it, "ease-in")}"/>')


def fluoride(x, y, t, dur=1.8, r=18):
    return (f'<g transform="translate({x} {y})"><g style="{an("land", dur, t, "1", "ease-out")}">'
            f'<circle r="{r}" fill="{FLUOR}" stroke="{FLUOR_D}" stroke-width="3"/>'
            f'<text y="{r * .38}" text-anchor="middle" font-size="{r * 1.1}" font-weight="900" fill="#fff" font-family="sans-serif">F</text></g></g>')


# ---------- tools ----------
def toothbrush(x, y, s=1.0, rot=0, color="#4AA3DF", soft=True):
    bristle = "#FFFFFF" if soft else "#E8F1F8"
    body = f"""<g transform="rotate({rot})">
  <rect x="-260" y="-16" width="330" height="32" rx="16" fill="{color}"/>
  <rect x="-250" y="-6" width="120" height="12" rx="6" fill="#FFFFFF" opacity=".35"/>
  <rect x="60" y="-20" width="120" height="40" rx="14" fill="{color}"/>
  {''.join(f'<rect x="{70 + i * 13}" y="-62" width="8" height="44" rx="4" fill="{bristle}" stroke="#C9D5DF" stroke-width="2"/>' for i in range(8))}
</g>"""
    return g(x, y, s, body)


def electric_brush(x, y, s=1.0, rot=0):
    body = f"""<g transform="rotate({rot})">
  <rect x="-280" y="-34" width="300" height="68" rx="30" fill="#F2F4F6" stroke="#B7C0C8" stroke-width="4"/>
  <circle cx="-170" cy="0" r="14" fill="#4AA3DF"/>
  <rect x="20" y="-12" width="120" height="24" rx="10" fill="#F2F4F6" stroke="#B7C0C8" stroke-width="3"/>
  <circle cx="160" cy="-10" r="34" fill="#4AA3DF"/>
  {''.join(f'<rect x="{140 + i * 10}" y="-58" width="6" height="26" rx="3" fill="#fff" stroke="#C9D5DF" stroke-width="1.5"/>' for i in range(5))}
</g>"""
    return g(x, y, s, body)


def paste_tube(x, y, s=1.0, label="۱۳۵۰ ppm"):
    body = f"""
  <path d="M-170 -60 L120 -70 L160 -40 L160 40 L120 70 L-170 60 Q-190 0 -170 -60 Z" fill="#FFFFFF" stroke="#B7C0C8" stroke-width="5"/>
  <path d="M-170 -60 L-120 -62 L-120 62 L-170 60 Q-190 0 -170 -60 Z" fill="#E4EAF0"/>
  <rect x="160" y="-26" width="46" height="52" rx="8" fill="#2F7FB8"/>
  <rect x="-80" y="-34" width="170" height="68" rx="14" fill="#E8F3FB"/>
  <text x="5" y="14" text-anchor="middle" font-size="34" font-weight="900" fill="#2F7FB8" font-family="Vazirmatn, sans-serif" direction="ltr">{label}</text>"""
    return g(x, y, s, body)


def glass_of_water(x, y, s=1.0):
    body = f"""
  <path d="M-80 -130 L80 -130 L66 130 Q64 150 44 150 L-44 150 Q-64 150 -66 130 Z" fill="rgba(226,238,246,.6)" stroke="#8CA6BA" stroke-width="5"/>
  <path d="M-73 -40 L73 -40 L66 130 Q64 150 44 150 L-44 150 Q-64 150 -66 130 Z" fill="{WATER}" opacity=".9"/>
  <path d="M-60 -110 L-52 120" stroke="#fff" stroke-width="8" opacity=".7" stroke-linecap="round"/>"""
    return g(x, y, s, body)


def mouthwash(x, y, s=1.0):
    body = f"""
  <rect x="-50" y="-210" width="100" height="50" rx="10" fill="#E8EEF3" stroke="#9AA8B4" stroke-width="4"/>
  <path d="M-90 -160 L90 -160 L100 -120 L100 170 Q100 190 80 190 L-80 190 Q-100 190 -100 170 L-100 -120 Z" fill="#7CC9C0" stroke="#4E9C93" stroke-width="5"/>
  <rect x="-70" y="-60" width="140" height="130" rx="12" fill="#FFFFFF" opacity=".92"/>
  <rect x="-50" y="-36" width="100" height="12" rx="6" fill="#C7D2DB"/><rect x="-50" y="-8" width="70" height="10" rx="5" fill="#DCE3E9"/>"""
    return g(x, y, s, body)


def floss_pick(x, y, s=1.0):
    return g(x, y, s, '<path d="M-30 -60 Q-60 -60 -60 -20 L-60 100 L-40 100 L-40 -20 Q-40 -40 -30 -40 L30 -40 Q40 -40 40 -20 L40 0" fill="none" stroke="#3FA7A0" stroke-width="16" stroke-linecap="round"/>'
             '<line x1="-50" y1="-20" x2="40" y2="-20" stroke="#FFFFFF" stroke-width="3"/>')


def interdental_brush(x, y, s=1.0, rot=0):
    body = f"""<g transform="rotate({rot})">
  <rect x="-200" y="-12" width="180" height="24" rx="12" fill="#F27C9A"/>
  <line x1="-20" y1="0" x2="80" y2="0" stroke="#9AA3AD" stroke-width="4"/>
  {''.join(f'<line x1="{-10 + i * 9}" y1="-16" x2="{-10 + i * 9}" y2="16" stroke="#E9EEF2" stroke-width="3"/>' for i in range(10))}
</g>"""
    return g(x, y, s, body)


def toothpick(x, y, s=1.0, rot=-20):
    return g(x, y, s, f'<g transform="rotate({rot})"><path d="M-160 0 L140 -8 L170 0 L140 8 Z" fill="#D9B77E" stroke="#A9864E" stroke-width="3"/></g>')


# ---------- time & icons ----------
def clock(x, y, s=1.0, t=None, hh=1, mm=0):
    hand_style = f'style="transform-origin: 0px 0px; {an("spin", 4.0, t, "infinite", "linear")}"' if t is not None else ""
    ha = (hh % 12) * 30 + mm * 0.5
    body = f"""
  <circle r="110" fill="#FFFFFF" stroke="{INK}" stroke-width="8"/>
  {''.join(f'<line x1="0" y1="-92" x2="0" y2="-78" stroke="{INK}" stroke-width="5" transform="rotate({a})"/>' for a in range(0, 360, 30))}
  <line x1="0" y1="0" x2="0" y2="-50" stroke="{INK}" stroke-width="9" stroke-linecap="round" transform="rotate({ha})"/>
  <line x1="0" y1="0" x2="0" y2="-80" stroke="{FLUOR_D}" stroke-width="6" stroke-linecap="round" transform="rotate({mm * 6})" {hand_style}/>
  <circle r="9" fill="{INK}"/>"""
    return g(x, y, s, body)


def timer_ring(x, y, t, dur, label, s=1.0, color="#2F7FB8"):
    """A ring that fills over `dur` seconds starting at t, with a label in the middle."""
    c = 2 * 3.14159 * 100
    body = (f'<circle r="100" fill="#fff" stroke="#E3E8EE" stroke-width="22"/>'
            f'<circle r="100" fill="none" stroke="{color}" stroke-width="22" stroke-linecap="round" transform="rotate(-90)" '
            f'stroke-dasharray="{c:.1f}" style="--c:{c:.1f}; stroke-dashoffset:{c:.1f}; {an("ringfill", dur, t, ease="linear")}"/>'
            f'<text y="22" text-anchor="middle" font-size="64" font-weight="900" fill="{INK}" font-family="Vazirmatn, sans-serif">{label}</text>')
    return g(x, y, s, body)


def moon(x, y, s=1.0):
    return g(x, y, s, '<path d="M30 -70 A80 80 0 1 0 70 40 A64 64 0 1 1 30 -70 Z" fill="#F4D35E" stroke="#C9A93A" stroke-width="4"/>')


def badge(x, y, ok=True, s=1.0):
    col = OK if ok else BAD
    mark = '<path d="M-26 2 L-8 20 L28 -18" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>' if ok else \
        '<path d="M-22 -22 L22 22 M22 -22 L-22 22" stroke="#fff" stroke-width="12" stroke-linecap="round"/>'
    return g(x, y, s, f'<circle r="48" fill="{col}"/>{mark}')


def lens(cx, cy, r, inner, t, clip_id):
    """Magnifier circle: shows `inner` (SVG drawn in the circle's own coordinates, centred at 0,0) inside a ringed lens."""
    return (f'<g style="transform-box: fill-box; transform-origin: center; {an("pop", .6, t)}">'
            f'<clipPath id="{clip_id}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 14}" fill="#fff" stroke="{INK}" stroke-width="10"/>'
            f'<g clip-path="url(#{clip_id})"><g transform="translate({cx} {cy})">{inner}</g></g></g>')


KEYFRAMES = """<style>
@keyframes wiggle { 0%, 100% { transform: translate(0, 0) rotate(0deg); } 25% { transform: translate(4px, -3px) rotate(6deg); } 75% { transform: translate(-4px, 3px) rotate(-6deg); } }
@keyframes acidfall { 0% { opacity: 0; transform: translateY(0); } 15% { opacity: 1; } 85% { opacity: 1; } 100% { opacity: 0; transform: translateY(var(--fall)); } }
@keyframes land { 0% { opacity: 0; transform: translateY(-160px) scale(.6); } 70% { opacity: 1; transform: translateY(6px) scale(1.05); } 100% { opacity: 1; transform: none; } }
@keyframes ringfill { to { stroke-dashoffset: 0; } }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes brush { 0%, 100% { transform: translateX(-40px); } 50% { transform: translateX(40px); } }
@keyframes brushv { 0%, 100% { transform: translateY(-20px); } 50% { transform: translateY(20px); } }
@keyframes wash { 0% { opacity: 0; transform: translateY(-140px); } 30% { opacity: .9; } 100% { opacity: 0; transform: translateY(260px); } }
@keyframes flossv { 0%, 100% { transform: translateY(-50px); } 50% { transform: translateY(40px); } }
@keyframes glow { 0%, 100% { opacity: .35; } 50% { opacity: .85; } }
@keyframes dissolve { from { opacity: 1; } to { opacity: .15; } }
@keyframes grow { from { transform: scale(0); } to { transform: scale(1); } }
@keyframes hl { 0% { opacity: 0; } 10%, 90% { opacity: .85; } 100% { opacity: 0; } }
@keyframes drip { 0% { opacity: 0; transform: translateY(0) scale(.4); } 30% { opacity: 1; transform: scale(1); } 100% { opacity: 1; transform: translateY(70px); } }
@keyframes zoomin { from { transform: scale(1); } to { transform: scale(1.6); } }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.06); } }
</style>"""
