"""«Short Pro»: photoreal 3D stills with depth parallax + a rich motion-graphics layer
(callouts that draw themselves, arrows, rings, magnifier lenses, particles, counters,
icons, moving cut-out objects, kinetic titles, light sweeps, flash transitions),
subtitles, human or TTS narration, music and whooshes. 1080x1920, 30 fps.

    python scripts/short_pro.py youtube/<folder>            # needs <folder>/vo/ (voice_import.py or tts.py)

<folder>/short.json
{
  "lang": "fa", "seed": 7, "lead": 0.6, "gap": 0.5, "end_secs": 5, "prefer": ["lofi"],
  "lines": [{"text": "...", "say": "...", "scene": "s1", "hook": true}, ...],
  "scenes": {"s1": {"image": "characters/out/x.jpg", "move": "push", "strength": 1.0,
                    "elements": [{"type": "callout", "at": "L2+0.3", "text": "مینا", "x": 300, "y": 400, "px": 520, "py": 700}, ...]}},
  "end": {"name": "...", "tag": "...", "extra": "...", "from_line": 22, "bg": "#0E6E78"}
}
Times: "L3" = line 3 starts, "L3+0.5", "S+1" = scene start + 1 s, "E-1" = scene end - 1 s, or seconds.
Element types: title, label, callout, arrow, ring, magnifier, particles, counter, icon, checklist,
compare, cutout, sweep, number, stamp (slam-in rubber stamp: text, x, y, color, rot, size), timer (ring filling over dur while counting 1..to: x, y, r, to, suffix), steps (step tracker: n, cur, y), dial (clock-face zones: x, y, r, zones, hi) (see ELEMENTS below). Coordinates are in the 1080x1920 frame.
"""
from __future__ import annotations

import base64
import json
import os
import math
import pathlib
import random
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import music  # noqa: E402
import audio_master  # noqa: E402
from reel_explain import clip  # noqa: E402

W, H, FPS = 1080, 1920, 30
FONTS = ROOT / "assets" / "fonts"
INK = "#13202B"
DARK_TITLES = (INK, "#0F2D4A", "#B91C1C")  # dark titles on bright stills get a white glow instead of a dark shadow


# ---------------- timeline ----------------
def timeline(sc, folder):
    nat = audio_master.load_voice(folder)
    if nat:                                   # narrator's voice as one natural track (no chopped words)
        lead = sc.get("lead", 0.6)
        L = [(round(lead + a, 3), round(lead + b, 3)) for a, b in nat[1]]
        return _spans(sc, L)
    t, L = sc.get("lead", 0.6), []
    for i, ln in enumerate(sc["lines"]):
        sec = len(clip(folder, i)) / music.SR
        L.append((round(t, 3), round(t + sec, 3)))
        t += sec + sc.get("gap", 0.5) + ln.get("pause", 0)
    return _spans(sc, L)


def _spans(sc, L):
    end_line = sc["end"].get("from_line", len(L))
    end_at = L[end_line][0] - 0.2 if end_line < len(L) else L[-1][1] + 0.5
    total = max(L[-1][1] + 0.8, end_at + sc.get("end_secs", 5))
    order, span = [], {}
    for i, ln in enumerate(sc["lines"][:end_line]):
        sid = ln["scene"]
        if sid not in span:
            order.append(sid)
            span[sid] = [L[i][0], L[i][1]]
        span[sid][1] = L[i][1]
    for k, sid in enumerate(order):
        span[sid][0] = 0.0 if k == 0 else span[sid][0] - 0.2
        span[sid][1] = (span[order[k + 1]][0] - 0.2) if k + 1 < len(order) else end_at
    return {"L": L, "order": order, "scene": {k: tuple(v) for k, v in span.items()}, "end_at": round(end_at, 3),
            "total": round(total, 3), "end_line": end_line}


def tval(v, T, sid):
    if isinstance(v, (int, float)):
        return float(v)
    s, e = T["scene"][sid]
    v = v.replace(" ", "")
    base, off = v, 0.0
    for sign in "+-":
        if sign in v[1:]:
            i = v.index(sign, 1)
            base, off = v[:i], float(v[i:])
            break
    if base.startswith("L"):
        b = T["L"][int(base[1:])][0]
    elif base == "S":
        b = s
    elif base == "E":
        b = e
    else:
        b = float(base)
    return b + off


# ---------------- elements ----------------
def an(name, dur, delay, it="1", ease="ease", fill="both"):
    return f"animation:{name} {dur:.3f}s {ease} {delay:.3f}s {it} {fill};"


def win(inner, a, b):
    """Show inner only between a and b (with fade in/out)."""
    return f'<div class="win" style="{an("win", max(.3, b - a), a, ease="linear")}">{inner}</div>'


ICONS = {
    "check": '<circle cx="50" cy="50" r="46" fill="#16A34A"/><path d="M28 52 L44 68 L74 34" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>',
    "cross": '<circle cx="50" cy="50" r="46" fill="#DC2626"/><path d="M32 32 L68 68 M68 32 L32 68" stroke="#fff" stroke-width="10" stroke-linecap="round"/>',
    "warning": '<path d="M50 8 L94 88 L6 88 Z" fill="#F59E0B" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><rect x="45" y="36" width="10" height="28" rx="4" fill="#fff"/><circle cx="50" cy="74" r="6" fill="#fff"/>',
    "clock": '<circle cx="50" cy="50" r="44" fill="#fff" stroke="#13202B" stroke-width="7"/><path d="M50 22 L50 50 L70 62" fill="none" stroke="#13202B" stroke-width="7" stroke-linecap="round"/>',
    "shield": '<path d="M50 6 L88 20 L84 58 Q78 84 50 96 Q22 84 16 58 L12 20 Z" fill="#2F86C8" stroke="#fff" stroke-width="5"/><path d="M33 52 L46 65 L68 38" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
    "drop": '<path d="M50 6 Q80 46 80 64 A30 30 0 0 1 20 64 Q20 46 50 6 Z" fill="#5AB0E8" stroke="#fff" stroke-width="5"/>',
    "moon": '<path d="M62 10 A42 42 0 1 0 90 66 A34 34 0 1 1 62 10 Z" fill="#F4D35E"/>',
    "tooth": '<path d="M20 22 Q20 6 38 8 Q50 12 62 8 Q80 6 80 22 Q82 40 74 54 L68 90 Q64 96 60 88 L54 64 Q50 58 46 64 L40 88 Q36 96 32 90 L26 54 Q18 40 20 22 Z" fill="#FBF8F0" stroke="#C9C0AC" stroke-width="5"/>',
    "chat": '<path d="M12 18 Q12 8 22 8 L78 8 Q88 8 88 18 L88 58 Q88 68 78 68 L44 68 L24 88 L26 68 L22 68 Q12 68 12 58 Z" fill="#fff" stroke="#5458DA" stroke-width="6"/><circle cx="34" cy="38" r="6" fill="#5458DA"/><circle cx="50" cy="38" r="6" fill="#5458DA"/><circle cx="66" cy="38" r="6" fill="#5458DA"/>',
    "goggles": '<path d="M8 40 Q8 28 20 28 L80 28 Q92 28 92 40 L92 56 Q92 70 78 70 L62 70 Q56 70 54 62 L52 56 Q50 52 48 56 L46 62 Q44 70 38 70 L22 70 Q8 70 8 56 Z" fill="#BFE3FF" stroke="#13202B" stroke-width="5"/>',
    "dentist": '<circle cx="50" cy="32" r="18" fill="#fff"/><path d="M18 94 Q18 58 50 58 Q82 58 82 94 Z" fill="#fff"/><path d="M40 62 L50 76 L60 62" fill="#2F86C8"/>',
}

PART = {
    "bacteria": lambda r: f'<svg viewBox="-30 -20 60 40" width="{r*3}" height="{r*2}"><ellipse rx="26" ry="15" fill="#7DBB4F" stroke="#4E8A2E" stroke-width="3"/><circle cx="-9" cy="-3" r="4" fill="#4E8A2E"/><circle cx="8" cy="5" r="3" fill="#4E8A2E"/></svg>',
    "sparkle": lambda r: f'<svg viewBox="-20 -20 40 40" width="{r*2}" height="{r*2}"><path d="M0 -18 L4 -4 L18 0 L4 4 L0 18 L-4 4 L-18 0 L-4 -4 Z" fill="#9FD8FF"/></svg>',
    "fluoride": lambda r: f'<svg viewBox="-20 -20 40 40" width="{r*2}" height="{r*2}"><circle r="17" fill="#4AA8E8" stroke="#fff" stroke-width="3"/><text y="7" text-anchor="middle" font-size="20" font-weight="900" fill="#fff" font-family="sans-serif">F</text></svg>',
    "bubble": lambda r: f'<svg viewBox="-20 -20 40 40" width="{r*2}" height="{r*2}"><circle r="16" fill="rgba(220,240,255,.35)" stroke="rgba(255,255,255,.9)" stroke-width="2.5"/><circle cx="-6" cy="-6" r="4" fill="#fff" opacity=".8"/></svg>',
    "acid": lambda r: f'<svg viewBox="-20 -24 40 48" width="{r*2}" height="{r*2.4}"><path d="M0 -20 Q16 2 16 10 A16 16 0 0 1 -16 10 Q-16 2 0 -20 Z" fill="#F28C38" stroke="#fff" stroke-width="2"/></svg>',
    "steam": lambda r: f'<svg viewBox="-20 -20 40 40" width="{r*3}" height="{r*3}"><circle r="16" fill="rgba(255,255,255,.35)"/></svg>',
    "germ": lambda r: f'<svg viewBox="-24 -24 48 48" width="{r*2}" height="{r*2}"><circle r="13" fill="#B05BD8"/>' + "".join(f'<line x1="0" y1="-13" x2="0" y2="-21" stroke="#B05BD8" stroke-width="4" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 45)) + "</svg>",
}


def el_html(e, T, sid, sc, folder, rng):
    a = tval(e.get("at", "S+0.3"), T, sid)
    b = tval(e.get("until", "E"), T, sid)
    k = e["type"]
    x, y = e.get("x", 540), e.get("y", 900)
    if k == "title":
        words = e["text"].split()
        spans = "".join(f'<span style="display:inline-block; {an("wordup", .55, a + i * .09, ease="cubic-bezier(.2,.9,.3,1.2)")}">{w}&nbsp;</span>' for i, w in enumerate(words))
        size = e.get("size", 84)
        return win(f'<div class="title" style="top:{y}px; font-size:{size}px; color:{e.get("color", "#fff")};{" text-shadow:0 2px 18px rgba(255,255,255,.95),0 0 4px #fff;" if e.get("color") in DARK_TITLES else ""}">{spans}</div>', a, b)
    if k == "label":
        # optional "bg"/"fg": colour chips (e.g. instrument colour codes); "size" overrides the font size
        css = (f"background:{e['bg']}; color:{e.get('fg', '#fff')}; " if e.get("bg") else "") + (f"font-size:{e['size']}px; " if e.get("size") else "")
        return win(f'<div class="anchor" style="left:{x}px; top:{y}px;"><p class="lab {e.get("cls", "")}" style="{css}{an("pop", .5, a)}">{e["text"]}</p></div>', a, b)
    if k == "callout":
        px, py = e["px"], e["py"]
        ln = math.hypot(px - x, py - y)
        col = e.get("color", "#FFFFFF")
        svg = (f'<svg class="full" viewBox="0 0 {W} {H}"><line x1="{x}" y1="{y}" x2="{px}" y2="{py}" stroke="{col}" stroke-width="5" stroke-linecap="round" '
               f'stroke-dasharray="{ln:.0f}" style="--len:{ln:.0f}; stroke-dashoffset:{ln:.0f}; {an("draw", .6, a + .15)}" filter="url(#sh)"/>'
               f'<circle cx="{px}" cy="{py}" r="14" fill="{col}" style="transform-box:fill-box; transform-origin:center; {an("dot", .4, a + .7)}"/>'
               f'<circle cx="{px}" cy="{py}" r="14" fill="none" stroke="{col}" stroke-width="4" style="transform-box:fill-box; transform-origin:center; {an("ping", 1.6, a + .9, "infinite", "ease-out")}"/></svg>')
        lab = f'<div class="anchor" style="left:{x}px; top:{y}px;"><p class="lab {e.get("cls", "dark")}" style="{an("pop", .5, a)}">{e["text"]}</p></div>'
        return win(svg + lab, a, b)
    if k == "arrow":
        x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
        cv = e.get("curve", .25)
        mx, my = (x1 + x2) / 2 - (y2 - y1) * cv, (y1 + y2) / 2 + (x2 - x1) * cv
        col = e.get("color", "#FFD84D")
        ang = math.degrees(math.atan2(y2 - my, x2 - mx))
        d = f"M{x1} {y1} Q{mx:.0f} {my:.0f} {x2} {y2}"
        ln = 1.2 * (math.hypot(mx - x1, my - y1) + math.hypot(x2 - mx, y2 - my))
        svg = (f'<svg class="full" viewBox="0 0 {W} {H}"><path d="{d}" fill="none" stroke="{col}" stroke-width="12" stroke-linecap="round" stroke-dasharray="{ln:.0f}" '
               f'style="--len:{ln:.0f}; stroke-dashoffset:{ln:.0f}; {an("draw", .7, a)}" filter="url(#sh)"/>'
               f'<g transform="translate({x2} {y2}) rotate({ang:.0f})"><path d="M0 0 L-34 -20 L-34 20 Z" fill="{col}" style="{an("fadein", .2, a + .6)}"/></g></svg>')
        return win(svg, a, b)
    if k == "ring":
        r = e.get("r", 80)
        col = e.get("color", "#FFD84D")
        svg = (f'<svg class="full" viewBox="0 0 {W} {H}"><circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="8" stroke-dasharray="{2*math.pi*r:.0f}" '
               f'style="--len:{2*math.pi*r:.0f}; stroke-dashoffset:{2*math.pi*r:.0f}; {an("draw", .8, a)}" filter="url(#sh)"/>'
               f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity=".12" style="transform-box:fill-box; transform-origin:center; {an("breathe", 1.8, a + .8, "infinite", "ease-in-out")}"/></svg>')
        return win(svg, a, b)
    if k == "magnifier":
        img = ROOT / sc["scenes"][sid]["image"]
        iw, ih = Image.open(img).size
        s = max(W * 1.12 / iw, H * 1.12 / ih)
        ox, oy = (iw * s - W) / 2, (ih * s - H) / 2
        z, r = e.get("zoom", 2.2), e.get("r", 230)
        cx, cy = e.get("cx", x), e.get("cy", y)
        bx, by = -((cx + ox) * z - r), -((cy + oy) * z - r)
        uri = f"data:image/jpeg;base64,{base64.b64encode(img.read_bytes()).decode()}"
        lens = (f'<div class="lens" style="left:{x - r}px; top:{y - r}px; width:{2*r}px; height:{2*r}px; background-image:url({uri}); '
                f'background-size:{iw*s*z:.0f}px {ih*s*z:.0f}px; background-position:{bx:.0f}px {by:.0f}px; {an("lens", .7, a, ease="cubic-bezier(.2,.9,.3,1.25)")}"></div>')
        return win(lens, a, b)
    if k == "particles":
        n, kind = e.get("count", 14), e.get("kind", "sparkle")
        bw, bh = e.get("w", 500), e.get("h", 400)
        motion = e.get("motion", "drift")
        out = []
        for i in range(n):
            r = rng.uniform(*e.get("size", (14, 26)))
            px, py = x - bw / 2 + rng.random() * bw, y - bh / 2 + rng.random() * bh
            dur = rng.uniform(2.2, 4.5)
            delay = a + rng.random() * 1.2
            dx, dy = {"drift": (rng.uniform(-60, 60), rng.uniform(-50, 50)), "rise": (rng.uniform(-30, 30), -rng.uniform(160, 320)),
                      "fall": (rng.uniform(-20, 20), rng.uniform(160, 300)), "swarm": (rng.uniform(-120, 120), rng.uniform(-90, 90)),
                      "attack": (e.get("tx", x) - px, e.get("ty", y + 200) - py)}[motion]
            it = "1" if motion == "attack" else "infinite"
            out.append(f'<div class="part" style="left:{px:.0f}px; top:{py:.0f}px; --dx:{dx:.0f}px; --dy:{dy:.0f}px; --rot:{rng.uniform(-90, 90):.0f}deg; '
                       f'{an("partmove", dur, delay, it, "ease-in-out")}">{PART[kind](r)}</div>')
        return win("".join(out), a, b)
    if k == "counter":
        fr, to, dur = e.get("from", 0), e["to"], e.get("dur", 1.6)
        steps = 12
        digits = "".join(
            f'<span class="cnum" style="{an("cnt", dur / steps, a + i * dur / steps, fill="none")}">{fa_num(round(fr + (to - fr) * (i + 1) / steps), sc)}{e.get("suffix", "")}</span>'
            for i in range(steps - 1))
        final = f'<span class="cnum" style="{an("fadein", .01, a + dur)}">{fa_num(to, sc)}{e.get("suffix", "")}</span>'
        return win(f'<div class="counter" style="left:{x}px; top:{y}px; font-size:{e.get("size", 150)}px; color:{e.get("color", "#fff")};">{digits}{final}</div>', a, b)
    if k == "icon":
        size = e.get("size", 140)
        return win(f'<div class="anchor" style="left:{x}px; top:{y}px;"><svg viewBox="0 0 100 100" width="{size}" height="{size}" style="{an("iconpop", .6, a, ease="cubic-bezier(.2,.9,.3,1.4)")}; overflow:visible; filter:drop-shadow(0 6px 14px rgba(0,0,0,.35));">{ICONS[e["name"]]}</svg></div>', a, b)
    if k == "checklist":
        rows = "".join(f'<div class="ck" style="{an("slidein", .5, a + i * e.get("step", .45))}"><svg viewBox="0 0 100 100" width="64" height="64">{ICONS["check"]}</svg><span>{t}</span></div>' for i, t in enumerate(e["items"]))
        return win(f'<div class="checklist" style="top:{y}px;">{rows}</div>', a, b)
    if k == "compare":
        L_, R_ = e["left"], e["right"]
        card = lambda c, side, d: (f'<div class="cmp {side}" style="{an("slide" + side, .6, a + d)}"><svg viewBox="0 0 100 100" width="96" height="96">{ICONS["check" if c.get("ok") else "cross"]}</svg>'
                                   f'<p>{c["title"]}</p></div>')
        return win(f'<div class="compare" style="top:{y}px;">{card(L_, "l", 0)}{card(R_, "r", .25)}</div>', a, b)
    if k == "cutout":
        img = ROOT / e["image"]
        uri = f"data:image/png;base64,{base64.b64encode(img.read_bytes()).decode()}"
        w = e.get("w", 420)
        pts = e.get("path", [[x, y], [x + 120, y]])
        dur = e.get("dur", 1.4)
        kf = "".join(f"{i * 100 / (len(pts) - 1):.1f}% {{ transform: translate({p[0] - w / 2:.0f}px,{p[1] - w / 2:.0f}px) rotate({e.get('rot', 0) + (p[2] if len(p) > 2 else 0)}deg); }}" for i, p in enumerate(pts))
        name = f"cut{abs(hash((e['image'], a))) % 10**8}"
        loop = "infinite" if e.get("loop", True) else "1"
        # "dim": darken the photo behind the prop (0-1) so a metal cut-out on a busy tray stays readable
        dim = f'<div style="position:absolute; inset:0; background:rgba(8,18,28,{e["dim"]}); {an("fadein", .4, a)}"></div>' if e.get("dim") else ""
        return (f'<style>@keyframes {name} {{ {kf} }}</style>' +
                win(dim + f'<img class="cut" src="{uri}" style="width:{w}px; {an(name, dur, a, loop, "ease-in-out", "both")}">', a, b))
    if k == "sweep":
        # light sweep: animate background-position inside a viewport-sized box (an oversized transformed layer
        # made Chromium drop the whole transparent overlay before the sweep started)
        b = min(b, a + e.get("dur", 1.4) + .1)
        return win(f'<div class="sweep" style="{an("sweep", e.get("dur", 1.4), a, ease="ease-in-out")}"></div>', a, b)
    if k == "steps":
        # step tracker: n dots, earlier steps done (check), current one pops and pulses
        n, cur, fa = e.get("n", 7), e["cur"], sc.get("lang", "fa") == "fa"
        dots = []
        for i in range(1, n + 1):
            st = "done" if i < cur else ("cur" if i == cur else "todo")
            lab = "✓" if st == "done" else fa_num(i, sc)
            anim = an("iconpop", .5, a + .1) + " " if st == "cur" else ""
            pulse = f'<i class="spulse" style="{an("ping", 1.6, a + .6, "infinite", "ease-out")}"></i>' if st == "cur" else ""
            dots.append(f'<b class="sd {st}" style="{anim}">{pulse}{lab}</b>')
        row = "".join(dots)
        return win(f'<div class="steps" style="top:{e.get("y", 150)}px; {an("up", .5, a)}">{row}</div>', a, b)
    if k == "dial":
        # clock-face diagram: zones are hour ranges that pop in one after another (e.g. four-handed dentistry
        # zones of activity); "zones": [{"from": 7, "to": 12, "color": "#2F86C8", "label": "Dentist"}], "step": delay between zones
        r, step = e.get("r", 300), e.get("step", .7)
        pt = lambda h, rr: (x + rr * math.sin(math.radians(h * 30)), y - rr * math.cos(math.radians(h * 30)))
        parts = [f'<circle cx="{x}" cy="{y}" r="{r}" fill="rgba(255,255,255,.9)" stroke="{INK}" stroke-width="8" style="transform-box:fill-box; transform-origin:center; {an("iconpop", .6, a)}"/>']
        for h in range(12):
            (x1, y1), (x2, y2) = pt(h, r - 8), pt(h, r - (34 if h % 3 == 0 else 20))
            parts.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{INK}" stroke-width="{7 if h % 3 == 0 else 4}" style="{an("fadein", .3, a + .3)}"/>')
        for h in (12, 3, 6, 9):
            tx, ty = pt(h, r + 46)
            parts.append(f'<text x="{tx:.0f}" y="{ty + 16:.0f}" text-anchor="middle" font-size="46" font-weight="900" fill="#fff" stroke="{INK}" stroke-width="3" paint-order="stroke" style="{an("fadein", .3, a + .3)}">{fa_num(h, sc)}</text>')
        for i, z in enumerate(e["zones"]):
            f, t = z["from"], z["to"] if z["to"] > z["from"] else z["to"] + 12
            (sx, sy), (ex, ey) = pt(f, r - 10), pt(t, r - 10)
            large = 1 if (t - f) > 6 else 0
            d = a + .6 + i * step
            parts.append(f'<path d="M{x} {y} L{sx:.0f} {sy:.0f} A{r - 10} {r - 10} 0 {large} 1 {ex:.0f} {ey:.0f} Z" fill="{z.get("color", "#2F86C8")}" opacity=".85" '
                         f'stroke="#fff" stroke-width="5" style="transform-box:view-box; transform-origin:{x}px {y}px; {an("pop", .5, d)}"/>')
            lx, ly = pt((f + t) / 2, r * .6)
            parts.append(f'<text x="{lx:.0f}" y="{ly + 14:.0f}" text-anchor="middle" font-size="{z.get("size", 40)}" font-weight="900" fill="#fff" style="{an("fadein", .3, d + .3)}">{z.get("label", "")}</text>')
        if e.get("hi") is not None:
            # yellow outline on one highlighted zone (index), e.g. the transfer zone
            z = e["zones"][e["hi"]]
            f, t = z["from"], z["to"] if z["to"] > z["from"] else z["to"] + 12
            (sx, sy), (ex, ey) = pt(f, r + 4), pt(t, r + 4)
            parts.append(f'<path d="M{x} {y} L{sx:.0f} {sy:.0f} A{r + 4} {r + 4} 0 {1 if (t - f) > 6 else 0} 1 {ex:.0f} {ey:.0f} Z" fill="none" stroke="#FFD84D" stroke-width="12" '
                         f'stroke-linejoin="round" style="{an("fadein", .3, a + .6 + len(e["zones"]) * step)}" filter="url(#sh)"/>')
        return win(f'<svg class="full" viewBox="0 0 {W} {H}">{"".join(parts)}</svg>', a, b)
    if k == "stamp":
        # rubber stamp that slams onto the frame: text, x, y, color, rot, size
        col, rot, size = e.get("color", "#DC2626"), e.get("rot", -12), e.get("size", 92)
        return win(f'<div class="anchor" style="left:{x}px; top:{y}px;"><p class="stamp" style="--r:{rot}deg; color:{col}; border-color:{col}; font-size:{size}px; {an("stampin", .45, a, ease="cubic-bezier(.3,1.4,.5,1)")}">{e["text"]}</p></div>', a, b)
    if k == "timer":
        # ring that fills clockwise over "dur" seconds while a number counts up to "to": x, y, r, to, suffix, color
        r, dur, col = e.get("r", 120), e.get("dur", 3.0), e.get("color", "#FFD84D")
        c = 2 * math.pi * (r - 14)
        to, suf = int(e.get("to", 30)), e.get("suffix", "s")
        nums = "".join(f'<span class="tnum" style="{an("cnt", dur / to, a + (i - 1) * dur / to, fill="none")}">{fa_num(i, sc)}<small>{suf}</small></span>' for i in range(1, to + 1))
        last = f'<span class="tnum" style="{an("fadein", .01, a + dur)}">{fa_num(to, sc)}<small>{suf}</small></span>'
        return win(f'<div class="timer" style="left:{x-r}px; top:{y-r}px; width:{2*r}px; height:{2*r}px; {an("pop", .4, a - .3)}">'
                   f'<svg viewBox="0 0 {2*r} {2*r}" width="{2*r}" height="{2*r}"><circle cx="{r}" cy="{r}" r="{r-14}" fill="rgba(8,18,28,.72)" stroke="rgba(255,255,255,.25)" stroke-width="16"/>'
                   f'<circle cx="{r}" cy="{r}" r="{r-14}" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round" transform="rotate(-90 {r} {r})" stroke-dasharray="{c:.1f}" stroke-dashoffset="{c:.1f}" style="{an("draw", dur, a, ease="linear")}"/></svg>'
                   f'<div class="tnums" style="font-size:{int(r*.62)}px">{nums}{last}</div></div>', a, b)
    if k == "number":
        return win(f'<div class="bignum" style="top:{y}px; color:{e.get("color", "#fff")}; {an("iconpop", .6, a)}">{e["text"]}</div>', a, b)
    raise ValueError(f"unknown element {k}")


def fa_num(n, sc):
    s = str(n)
    return s.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")) if sc.get("lang", "fa") == "fa" else s


def page(sc, T, folder):
    rng = random.Random(sc.get("seed", 7))
    fa = sc.get("lang", "fa") == "fa"
    body = []
    for sid in T["order"]:
        s, e = T["scene"][sid]
        els = "".join(el_html(x, T, sid, sc, folder, rng) for x in sc["scenes"][sid].get("elements", []))
        zoom = .07 * sc["scenes"][sid].get("strength", 1.0) if sc["scenes"][sid].get("move", "push") in ("push", "orbit", "rise") else .03
        # anchored layer follows the background's zoom so callouts stay on their target
        body.append(f'<section style="{an("scene", e - s + .2, s, ease="linear")}"><div class="cam" style="--z:{1 + zoom:.3f}; {an("cam", e - s + .2, s, ease="ease-in-out")}">{els}</div>'
                    f'<div class="flash" style="{an("flash", .45, s)}"></div></section>')
    subs = []
    for i, ln in enumerate(sc["lines"][:T["end_line"]]):
        a, b = T["L"][i]
        b = min(b + sc.get("gap", .5) * .8, T["end_at"])
        cls = "sub hook" if ln.get("hook") else "sub"
        # "parts": [["first half", 0], ["second half", 3.4]] = one caption per spoken phrase (offset s from line start),
        # so no caption needs more than 2 lines; "\n" in a text forces a line break at a natural place.
        parts = ln.get("parts") or [[ln["text"], 0]]
        for k, (txt, off) in enumerate(parts):
            pa = a + off
            pb = (a + parts[k + 1][1]) if k + 1 < len(parts) else b
            txt = txt.replace("\n", "<br>")
            subs.append(f'<p class="{cls}" style="{an("sub", pb - pa, pa, ease="linear")}"><span>{txt}</span></p>')
    end = sc["end"]
    e0 = T["end_at"]
    prog = f'<div class="prog" style="{an("prog", e0, 0, ease="linear")}"></div>'
    endc = (f'<div class="endc" style="background:{end.get("bg", "#0E6E78")}; {an("endc", T["total"] - e0 + 1, e0, ease="linear")}">'
            f'<div class="eico" style="{an("iconpop", .7, e0 + .2)}"><svg viewBox="0 0 100 100" width="220" height="220">{ICONS["tooth"]}</svg></div>'
            f'<p class="ename" style="{an("up", .6, e0 + .5)}">{end["name"]}</p><p class="etag" style="{an("up", .6, e0 + .7)}">{end["tag"]}</p>'
            f'<p class="eextra" style="{an("up", .6, e0 + 1.1)}">{end.get("extra", "")}</p></div>')
    return f"""<!doctype html><html lang="{sc.get('lang', 'fa')}" dir="ltr"><head><meta charset="utf-8"><style>
@font-face {{ font-family: V; font-weight: 500; src: url('{(FONTS / "Vazirmatn-Medium.ttf").as_uri()}'); }}
@font-face {{ font-family: V; font-weight: 700; src: url('{(FONTS / "Vazirmatn-Bold.ttf").as_uri()}'); }}
@font-face {{ font-family: V; font-weight: 900; src: url('{(FONTS / "Vazirmatn-Black.ttf").as_uri()}'); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: transparent; font-family: V, sans-serif; color: #fff; }}
section, .cam, .full {{ position: absolute; inset: 0; }}
section {{ opacity: 0; }}
.cam {{ transform-origin: 50% 50%; }}
.full {{ width: {W}px; height: {H}px; overflow: visible; }}
.win {{ position: absolute; inset: 0; opacity: 0; }}
.anchor {{ position: absolute; transform: translate(-50%, -50%); }}
.lab {{ white-space: nowrap; background: rgba(255,255,255,.96); color: {INK}; font-weight: 800; font-size: 44px; padding: 12px 30px; border-radius: 40px;
  box-shadow: 0 10px 28px rgba(0,0,0,.35); }}
.lab.dark {{ background: rgba(19,32,43,.92); color: #fff; }} .lab.ok {{ background: #16A34A; color: #fff; }} .lab.bad {{ background: #DC2626; color: #fff; }}
.lab.blue {{ background: #2F86C8; color: #fff; }}
.title {{ position: absolute; left: 60px; right: 60px; text-align: center; font-weight: 900; line-height: 1.35; text-shadow: 0 6px 24px rgba(0,0,0,.55); }}
.lens {{ position: absolute; border-radius: 50%; border: 10px solid #fff; box-shadow: 0 18px 50px rgba(0,0,0,.5), inset 0 0 40px rgba(0,0,0,.25); background-repeat: no-repeat; }}
.part {{ position: absolute; }}
.counter {{ position: absolute; transform: translate(-50%, -50%); font-weight: 900; text-shadow: 0 8px 30px rgba(0,0,0,.5); }}
.cnum {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); opacity: 0; white-space: nowrap; }}
.checklist {{ position: absolute; left: 90px; right: 90px; }}
.ck {{ display: flex; align-items: center; gap: 26px; margin: 22px 0; padding: 18px 30px; background: rgba(255,255,255,.95); border-radius: 30px; color: {INK};
  font-weight: 900; font-size: 50px; box-shadow: 0 12px 30px rgba(0,0,0,.3); }}
.compare {{ position: absolute; left: 60px; right: 60px; display: flex; gap: 30px; }}
.cmp {{ flex: 1; background: rgba(255,255,255,.95); border-radius: 36px; padding: 40px 20px; text-align: center; color: {INK}; font-weight: 900; font-size: 46px;
  box-shadow: 0 14px 34px rgba(0,0,0,.35); }}
.cmp p {{ margin-top: 18px; line-height: 1.4; }}
.cut {{ position: absolute; left: 0; top: 0; filter: drop-shadow(0 24px 30px rgba(0,0,0,.45)); }}
.sweep {{ position: absolute; inset: 0; background: linear-gradient(105deg, transparent 40%, rgba(255,255,255,.28) 50%, transparent 60%) no-repeat; background-size: 300% 100%; }}
.stamp {{ position: absolute; left: 0; top: 0; transform: translate(-50%,-50%) rotate(var(--r)); white-space: nowrap; font-weight: 900; letter-spacing: 3px; padding: 6px 28px; border: 10px solid; border-radius: 18px; background: rgba(255,255,255,.88); box-shadow: 0 10px 30px rgba(0,0,0,.35); }}
.timer {{ position: absolute; }}
.timer svg {{ position: absolute; inset: 0; }}
.tnums {{ position: absolute; inset: 0; display: grid; place-items: center; color: #fff; font-weight: 900; }}
.tnums span {{ grid-area: 1 / 1; opacity: 0; }}
.tnums small {{ font-size: .45em; margin-left: 4px; }}
.bignum {{ position: absolute; left: 0; right: 0; text-align: center; font-weight: 900; font-size: 260px; text-shadow: 0 10px 40px rgba(0,0,0,.5); }}
.steps {{ position: absolute; left: 0; right: 0; display: flex; justify-content: center; gap: 22px; }}
.sd {{ position: relative; width: 92px; height: 92px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 46px;
  box-shadow: 0 8px 22px rgba(0,0,0,.35); }}
.sd.todo {{ background: rgba(255,255,255,.55); color: {INK}; }} .sd.done {{ background: #16A34A; color: #fff; }}
.sd.cur {{ background: #FFD84D; color: {INK}; width: 112px; height: 112px; font-size: 56px; }}
.spulse {{ position: absolute; inset: 0; border-radius: 50%; border: 5px solid #FFD84D; }}
.flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; }}
.sub {{ position: absolute; left: 60px; right: 60px; bottom: 330px; text-align: center; opacity: 0; }}
.sub span {{ display: inline-block; background: rgba(255,255,255,.96); color: {INK}; font-weight: 800; font-size: 50px; line-height: 1.55; padding: 22px 40px;
  border-radius: 34px; box-shadow: 0 12px 34px rgba(0,0,0,.35); text-wrap: balance; }}
.sub.hook span {{ background: {INK}; color: #fff; font-weight: 900; font-size: 60px; }}
.prog {{ position: absolute; top: 0; {'right' if fa else 'left'}: 0; height: 10px; width: {W}px; background: linear-gradient(90deg, #2FD3C8, #2F86C8); transform-origin: {'right' if fa else 'left'}; }}
.endc {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }}
.ename {{ margin-top: 40px; font-weight: 900; font-size: 92px; }} .etag {{ margin-top: 14px; font-weight: 500; font-size: 48px; opacity: .9; }}
.eextra {{ margin: 60px 80px 0; font-weight: 500; font-size: 42px; line-height: 1.7; text-align: center; opacity: .95; }}
@keyframes scene {{ 0% {{ opacity: 0; }} 2% {{ opacity: 1; }} 98% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes cam {{ from {{ transform: scale(1); }} to {{ transform: scale(var(--z)); }} }}
@keyframes win {{ 0% {{ opacity: 0; }} 4% {{ opacity: 1; }} 96% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes flash {{ 0% {{ opacity: .55; }} 100% {{ opacity: 0; }} }}
@keyframes pop {{ 0% {{ opacity: 0; transform: scale(.6); }} 70% {{ opacity: 1; transform: scale(1.06); }} 100% {{ opacity: 1; transform: none; }} }}
@keyframes iconpop {{ 0% {{ opacity: 0; transform: scale(0) rotate(-20deg); }} 100% {{ opacity: 1; transform: none; }} }}
@keyframes wordup {{ from {{ opacity: 0; transform: translateY(60px) scale(.9); }} to {{ opacity: 1; transform: none; }} }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(40px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes dot {{ from {{ transform: scale(0); }} to {{ transform: scale(1); }} }}
@keyframes ping {{ 0% {{ transform: scale(1); opacity: .9; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
@keyframes breathe {{ 0%, 100% {{ transform: scale(1); opacity: .08; }} 50% {{ transform: scale(1.08); opacity: .2; }} }}
@keyframes lens {{ from {{ opacity: 0; transform: scale(.2); }} to {{ opacity: 1; transform: none; }} }}
@keyframes partmove {{ 0% {{ opacity: 0; transform: translate(0,0) rotate(0); }} 15% {{ opacity: 1; }} 85% {{ opacity: 1; }}
  100% {{ opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--rot)); }} }}
@keyframes cnt {{ 0% {{ opacity: 1; }} 99% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes slidein {{ from {{ opacity: 0; transform: translateX({'-' if not fa else ''}120px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes slidel {{ from {{ opacity: 0; transform: translateX(-200px) rotate(-6deg); }} to {{ opacity: 1; transform: none; }} }}
@keyframes slider {{ from {{ opacity: 0; transform: translateX(200px) rotate(6deg); }} to {{ opacity: 1; transform: none; }} }}
@keyframes sweep {{ from {{ background-position: 100% 0; }} to {{ background-position: 0% 0; }} }}
@keyframes sub {{ 0% {{ opacity: 0; transform: translateY(16px); }} 5% {{ opacity: 1; transform: none; }} 95% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes stampin {{ 0% {{ opacity: 0; transform: translate(-50%,-50%) rotate(var(--r)) scale(2.6); }} 100% {{ opacity: 1; transform: translate(-50%,-50%) rotate(var(--r)) scale(1); }} }}
@keyframes prog {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes endc {{ 0% {{ opacity: 0; }} 8% {{ opacity: 1; }} 100% {{ opacity: 1; }} }}
</style></head><body>
<svg width="0" height="0" style="position:absolute"><filter id="sh"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-opacity=".45"/></filter></svg>
<!-- the root stays LTR: with dir=rtl on <html>, Chromium shifted transparent screenshots ~40 px to the right -->
<div id="root" dir="{'rtl' if fa else 'ltr'}" style="position:absolute; inset:0; overflow:hidden;">{''.join(body)}{''.join(subs)}{prog}{endc}</div>
</body></html>"""


# ---------------- audio ----------------
def whoosh(dur=.5, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * music.SR)
    x = rng.standard_normal(n)
    t = np.arange(n) / n
    out = np.zeros(n)
    for c in (600, 1400, 3200):
        out += music.lowpass(x, c) * np.exp(-((t - .45) ** 2) / .03)
    return out / (np.abs(out).max() + 1e-9) * .5


def soundtrack(sc, T, folder, style):
    """Owner 2026-12-25: no code-synthesised music; a licensed calm track sits ~22 dB under the voice.
    sc["bed"]: "auto" (default: library pick by sc["mood"]), "none", "synth" (legacy) or a file path."""
    n = int(T["total"] * music.SR)
    vo = np.zeros(n, np.float32)
    nat = audio_master.load_voice(folder)
    if nat:
        s0 = int(sc.get("lead", 0.6) * music.SR)
        m = min(len(nat[0]), n - s0)
        vo[s0:s0 + m] = nat[0][:m]
    else:
        for i in range(len(sc["lines"])):
            x = clip(folder, i)
            s = int(T["L"][i][0] * music.SR)
            m = min(len(x), n - s)
            vo[s:s + m] += x[:m]
    vo = vo / (np.abs(vo).max() + 1e-9) * .7
    mode = sc.get("bed", "auto")
    if mode == "synth":
        bed = music.duck(music.make(T["total"], sc.get("seed", 7), T["end_at"], style), vo, .65) * .28
    elif mode == "none":
        bed = np.zeros((n, 2), np.float32)
    else:
        path = mode if mode != "auto" else None
        if path is None:
            extra = [os.environ["YT_MUSIC_DIR"]] if os.environ.get("YT_MUSIC_DIR") else []
            path, meta = audio_master.pick_track(sc.get("mood"), sc.get("seed", 7), extra_dirs=extra)
            if meta:
                (folder / "music.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        b = audio_master.load_bed(path, n) if path else np.zeros(n, np.float32)
        bed = np.repeat(audio_master.mix_bed(vo, b)[:, None], 2, 1)
    fx = np.zeros(n)
    for k, sid in enumerate(T["order"][1:], 1):
        s = int(max(0, T["scene"][sid][0] - .25) * music.SR)
        w = whoosh(.5, k)
        fx[s:s + len(w)] += w[:max(0, n - s)] * .12
    mix = bed + (vo + fx)[:, None]
    return mix / max(1.0, np.abs(mix).max() / .95)


# ---------------- render ----------------
def build(folder, out):
    from playwright.sync_api import sync_playwright
    sc = json.loads((folder / "short.json").read_text(encoding="utf-8"))
    T = timeline(sc, folder)
    style = sc.get("music") or music.pick_style(seed=sc.get("seed", 7), prefer=sc.get("prefer"))
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        # background: parallax per scene (scene lengths + 0.5 s crossfade overlap)
        shots = []
        for k, sid in enumerate(T["order"]):
            s, e = T["scene"][sid]
            if k + 1 == len(T["order"]):
                e = T["total"]
            secs = e - s + (.5 if k + 1 < len(T["order"]) else 0)
            c = sc["scenes"][sid]
            shots.append({"image": str(ROOT / c["image"]), "secs": round(secs, 3), "move": c.get("move", "push"), "strength": c.get("strength", 1.0)})
        (t / "shots.json").write_text(json.dumps(shots))
        subprocess.run([sys.executable, str(ROOT / "scripts" / "parallax.py"), str(t / "shots.json"), str(t / "bg.mp4")], check=True)
        (t / "overlay.html").write_text(page(sc, T, folder), encoding="utf-8")
        music.save(str(t / "raw.wav"), soundtrack(sc, T, folder, style))
        audio_master.master(str(t / "raw.wav"), str(t / "audio.wav"))
        nf = int(round(T["total"] * FPS))
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(t / "bg.mp4"), "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
             "-i", str(t / "audio.wav"), "-filter_complex", "[0:v]tpad=stop_mode=clone:stop_duration=5[b];[b][1:v]overlay=0:0:shortest=1[v]",
             "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
             "-ar", "44100", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE)
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": W, "height": H})
            pg.goto((t / "overlay.html").as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(400)
            pg.evaluate("document.getAnimations().forEach(a => a.pause())")
            pg.evaluate("document.getAnimations().forEach(a => a.currentTime = 0)")
            pg.wait_for_timeout(200)
            pg.screenshot(omit_background=True)
            for f in range(nf):
                pg.evaluate(f"document.getAnimations().forEach(a => a.currentTime = {f * 1000 / FPS})")
                enc.stdin.write(pg.screenshot(type="png", omit_background=True))
            br.close()
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("ffmpeg failed")
    music.log_style(folder.name, style, sc.get("seed", 7))
    return {"total": T["total"], "style": style, "scenes": len(T["order"])}


if __name__ == "__main__":
    d = ROOT / sys.argv[1]
    print(json.dumps(build(d, d / "reel.mp4"), ensure_ascii=False))
