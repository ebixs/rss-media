"""Original music beds for reels, made entirely in code (no samples, no
copyright questions). Six styles, so reels don't all sound the same:

    lofi       Rhodes-like electric piano, swung hats, vinyl crackle
    santur     santur-like hammered strings in dastgah Shur (with koron), daf
    marimba    bright marimba ostinato, shaker, soft bass
    ambient    slow string pad and glass bells, no drums (stories)
    cinematic  piano ostinato, low strings swell, deep hits
    guitar     nylon fingerstyle (Karplus-Strong), cello bass, shaker

Long beds get sections (intro, A, B, break, A') so a 55 s reel doesn't loop
one bar. `pick_style()` reads music-log.json and avoids the last styles used.

    python scripts/music.py out.wav [--seconds 15] [--seed 7] [--end 11.5] [--style santur]

`--end` is when the end card starts: drums drop out there and a final chord
lands on it. `duck(bed, voice)` lowers the bed under a voice-over.
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve, lfilter

SR = 44100
STYLES = ["lofi", "santur", "marimba", "ambient", "cinematic", "guitar"]
LOG = Path(__file__).resolve().parent.parent / "music-log.json"


# ---------- helpers ----------
def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def highpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    return x - lowpass(x, cutoff)


def env(n: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, a_n, False), np.linspace(1, s, d_n, False),
                        np.full(s_n, s), np.linspace(s, 0, r_n)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def place(buf: np.ndarray, sig: np.ndarray, t: float, pan: float = 0.5, gain: float = 1.0) -> None:
    s = int(t * SR)
    if s >= buf.shape[0] or s < 0:
        return
    m = min(len(sig), buf.shape[0] - s)
    buf[s:s + m, 0] += sig[:m] * gain * np.sqrt(1 - pan)
    buf[s:s + m, 1] += sig[:m] * gain * np.sqrt(pan)


# ---------- instruments ----------
def epiano(f: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    mod = (1.6 * np.exp(-t * 4)) * np.sin(2 * np.pi * f * t)
    tone = np.sin(2 * np.pi * f * t + mod) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
    return tone * np.exp(-t * 1.6) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)) * env(n, 0.004, 0, 1, 0.08)


def piano(f: float, dur: float, rng) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, amp in enumerate((1, .5, .3, .18, .1, .06), 1):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        out += amp * np.sin(2 * np.pi * fk * t + rng.random()) * np.exp(-t * (1.2 + 0.9 * k))
    ham = highpass(rng.standard_normal(n), 2000) * np.exp(-t * 200) * 0.08
    return (out + ham) * env(n, 0.002, 0, 1, 0.1)


def ks(f: float, dur: float, rng, bright: float = 0.5, decay: float = 0.996) -> np.ndarray:
    """Karplus-Strong plucked/hammered string (comb filter via lfilter)."""
    n = int(dur * SR)
    N = max(2, int(SR / f))
    burst = rng.uniform(-1, 1, N)
    burst = lowpass(lowpass(burst, 700 + 4000 * bright), 900 + 5000 * bright)
    x = np.zeros(n)
    x[:N] = burst
    a = np.zeros(N + 2)
    a[0], a[N], a[N + 1] = 1, -decay / 2, -decay / 2
    y = lfilter([1], a, x)
    y = lowpass(y, 1200 + 6000 * bright)
    return y / (np.abs(y).max() + 1e-9) * env(n, 0.001, 0, 1, 0.05)


def mallet(f: float, dur: float, ratio: float = 3.93, dec: float = 5.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) + 0.35 * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec * 4)) * env(n, 0.002, 0, 1, 0.05)


def bell(f: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 1.2), (2.76, .4, 2.5), (5.4, .2, 4), (8.93, .1, 6)))
    return out * env(n, 0.003, 0, 1, 0.3)


def strings(freqs, dur: float, rng, cutoff: float = 1600, attack: float = 0.8) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.09, 0.0, 0.08):
            ff = f * 2 ** (det / 12) * (1 + 0.002 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6))
            out += 2 * ((np.cumsum(ff) / SR + rng.random()) % 1) - 1
    out = lowpass(lowpass(out, cutoff), cutoff * 1.4) / (3 * len(freqs))
    return out * env(n, attack, 0.3, 0.85, min(1.2, dur * 0.4))


def bass(f: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return s * env(n, 0.01, 0.2, 0.6, 0.15)


def kick(dur: float = 0.45, depth: float = 90) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 46 + depth * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)


def snare(rng, dur: float = 0.25) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (0.6 * highpass(rng.standard_normal(n), 1800) * np.exp(-t * 22) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30))


def hat(rng, dur: float = 0.08, open_: bool = False) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return highpass(rng.standard_normal(n), 7000) * np.exp(-t * (18 if open_ else 70))


def shaker(rng, dur: float = 0.1) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return highpass(rng.standard_normal(n), 5000) * (t / dur) ** 0.5 * np.exp(-t * 40)


def daf(rng, kind: str) -> np.ndarray:
    """Frame drum: 'dum' = deep centre, 'tak' = rim slap, both with jingle rings."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    jing = lowpass(highpass(rng.standard_normal(n), 5000), 9000) * np.exp(-t * 22) * (1 + 0.5 * np.sin(2 * np.pi * 31 * t)) * 0.5
    if kind == "dum":
        f = 70 + 60 * np.exp(-t * 25)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
        return body + 0.25 * jing
    body = lowpass(highpass(rng.standard_normal(n), 700), 3500) * np.exp(-t * 55) + 0.6 * np.sin(2 * np.pi * 380 * t) * np.exp(-t * 35)
    return 0.7 * body + 0.35 * jing


def crackle(n: int, rng) -> np.ndarray:
    x = np.zeros(n)
    idx = rng.integers(0, n, n // 2500)
    x[idx] = rng.uniform(-1, 1, len(idx))
    return lowpass(x, 3000) * 0.9 + lowpass(rng.standard_normal(n), 300) * 0.004


# ---------- styles ----------
# Each style returns (stereo buffer, drums buffer). Drums are kept apart so they
# can stop at the end card.
MAJ_PROGS = [[[0, 4, 7, 11], [9, 12, 16, 19], [5, 9, 12, 16], [7, 11, 14, 17]],
             [[0, 4, 7, 14], [7, 11, 14, 17], [9, 12, 16, 19], [5, 9, 12, 16]],
             [[5, 9, 12, 16], [7, 11, 14, 17], [4, 7, 11, 14], [9, 12, 16, 19]]]
LOFI_PROGS = [[[2, 5, 9, 12], [7, 11, 14, 17], [0, 4, 7, 11], [9, 12, 16, 19]],   # ii V I vi (7ths)
              [[9, 12, 16, 19], [2, 5, 9, 12], [7, 11, 14, 17], [0, 4, 7, 11]],
              [[5, 9, 12, 16], [4, 7, 11, 14], [2, 5, 9, 12], [0, 4, 7, 14]]]
MIN_PROGS = [[[0, 3, 7], [8, 12, 15], [3, 7, 10], [10, 14, 17]],                  # i VI III VII
             [[0, 3, 7], [5, 8, 12], [8, 12, 15], [7, 11, 14]],
             [[0, 3, 7, 10], [10, 14, 17], [8, 12, 15], [5, 8, 12]]]
# Dastgah Shur on the root: 1, 2 koron (-0.5), b3, 4, 5, b6, b7
SHUR = [0, 1.5, 3, 5, 7, 8, 10, 12]


def sections(seconds: float, bar: float):
    """Bar index -> section name, so long beds change texture."""
    bars = int(np.ceil(seconds / bar)) + 1
    out = []
    for b in range(bars):
        frac = b * bar / max(seconds, 1)
        if b == 0:
            out.append("intro")
        elif seconds > 24 and 0.42 <= frac < 0.62:
            out.append("B")
        elif seconds > 24 and 0.62 <= frac < 0.72:
            out.append("break")
        else:
            out.append("A")
    return out


def style_lofi(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    bpm = float(rng.choice([72, 76, 80, 84]))
    beat, root = 60 / bpm, int(rng.choice([57, 59, 60, 62]))
    prog = LOFI_PROGS[int(rng.integers(3))]
    bar = 4 * beat
    for b, sec in enumerate(sections(seconds, bar)):
        ch = prog[b % 4]
        t0 = b * bar
        if t0 >= seconds:
            break
        for k, iv in enumerate(ch):
            place(mus, epiano(hz(root + iv - 12), bar * 1.1), t0 + k * 0.012, 0.3 + 0.13 * k, 0.16)
        place(mus, bass(hz(root + ch[0] - 24), bar * 0.9), t0, 0.5, 0.22)
        if sec in ("A", "B"):
            for k in range(3):   # little melody fills
                if rng.random() < 0.6:
                    iv = ch[int(rng.integers(len(ch)))] + 12
                    place(mus, epiano(hz(root + iv), 0.8), t0 + (1.5 + k) * beat, 0.6, 0.08)
        if sec == "intro" or sec == "break" or t0 >= end_at:
            continue
        for q in range(4):
            tq = t0 + q * beat
            if q in (0, 2):
                place(dr, kick(0.4, 70), tq, 0.5, 0.5)
            if q in (1, 3):
                place(dr, lowpass(snare(rng), 4000), tq, 0.5, 0.22)
            place(dr, hat(rng), tq, 0.6, 0.06)
            place(dr, hat(rng), tq + beat * 0.62, 0.62, 0.04)   # swing
    cr = crackle(n, rng)
    mus[:, 0] += cr * 0.05
    mus[:, 1] += np.roll(cr, 777) * 0.05
    mus = np.stack([lowpass(mus[:, 0], 5000), lowpass(mus[:, 1], 5000)], 1)
    return mus, dr, root + prog[0][0], prog[0]


def style_santur(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    bpm = float(rng.choice([84, 90, 96]))           # dotted-quarter pulse in 6/8
    eighth = 60 / bpm / 2
    bar = 6 * eighth
    root = int(rng.choice([62, 64, 67]))           # D, E, G Shur
    motif_len = 6
    motif = [int(x) for x in rng.choice([0, 1, 2, 3, 4, 2, 1, 0], motif_len)]
    secs = sections(seconds, bar)
    for b, sec in enumerate(secs):
        t0 = b * bar
        if t0 >= seconds:
            break
        # drone: root + fifth, low strings
        if b % 2 == 0:
            place(mus, strings([hz(root - 24), hz(root - 17)], bar * 2.2, rng, 900, 0.6), t0, 0.5, 0.18)
        if sec == "intro":
            for k in range(3):
                place(mus, ks(hz(root + SHUR[k * 2 % 7]), 1.6, rng, 0.85, 0.997), t0 + k * 2 * eighth, 0.4, 0.22)
            continue
        shift = {"A": 0, "B": 2, "break": 4}[sec] + (b % 2)
        for k in range(6):
            deg = (motif[(k + b) % motif_len] + shift) % 7
            if sec == "B" and k % 3 == 2:
                deg = (deg + 2) % 7
            note = root + SHUR[deg]
            tk = t0 + k * eighth
            if tk >= end_at:
                break
            # santur tremolo on long notes, single strike otherwise
            if k in (2, 5) and rng.random() < 0.7:
                for r in range(4):
                    place(mus, ks(hz(note), 0.5, rng, 0.9, 0.995), tk + r * eighth / 4, 0.35 + 0.1 * (r % 2), 0.12)
            else:
                place(mus, ks(hz(note), 1.4, rng, 0.9, 0.997), tk, 0.3 + 0.1 * (k % 3), 0.2)
                place(mus, ks(hz(note + 12), 1.0, rng, 0.9, 0.996), tk + 0.004, 0.7, 0.06)
        if sec == "break" or t0 >= end_at:
            continue
        # daf in 6/8: dum . tak dum tak .
        for k, kind in enumerate(["dum", None, "tak", "dum", "tak", None]):
            if kind:
                place(dr, daf(rng, kind), t0 + k * eighth, 0.5, 0.42 if kind == "dum" else 0.28)
    return mus, dr, root, [0, 3, 7]


def style_marimba(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    bpm = float(rng.choice([100, 104, 108, 112]))
    beat, root = 60 / bpm, int(rng.choice([60, 62, 65, 67]))
    prog = MAJ_PROGS[int(rng.integers(3))]
    bar = 4 * beat
    pent = [0, 2, 4, 7, 9]
    patt = [int(x) for x in rng.choice(5, 8)]
    for b, sec in enumerate(sections(seconds, bar)):
        ch = prog[b % 4]
        t0 = b * bar
        if t0 >= seconds:
            break
        place(mus, strings([hz(root + iv - 12) for iv in ch[:3]], bar * 1.1, rng, 1200, 0.3), t0, 0.5, 0.09)
        place(mus, bass(hz(root + ch[0] - 24), beat * 1.8), t0, 0.5, 0.25)
        place(mus, bass(hz(root + ch[0] - 24), beat * 1.5), t0 + 2.5 * beat, 0.5, 0.18)
        if sec == "intro":
            continue
        for k in range(8):
            tk = t0 + k * beat / 2
            if tk >= end_at + bar:
                break
            iv = pent[(patt[k] + (2 if sec == "B" else 0)) % 5] + (ch[0] if k % 4 == 0 else 0)
            place(mus, mallet(hz(root + iv + 12), 0.7), tk, 0.25 + 0.5 * (k % 2), 0.2 if k % 2 == 0 else 0.13)
        if sec == "break" or t0 >= end_at:
            continue
        for q in range(8):
            place(dr, shaker(rng), t0 + q * beat / 2, 0.7, 0.07 if q % 2 else 0.04)
        for q in (1, 3):
            place(dr, highpass(snare(rng, 0.15), 1200), t0 + q * beat, 0.45, 0.12)   # soft clap
        place(dr, kick(0.4, 60), t0, 0.5, 0.35)
    return mus, dr, root + prog[0][0], prog[0]


def style_ambient(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    root = int(rng.choice([57, 60, 62, 64]))
    prog = (MAJ_PROGS + MIN_PROGS)[int(rng.integers(6))]
    bar = float(rng.choice([4.0, 4.8, 5.4]))
    for b in range(int(np.ceil(seconds / bar)) + 1):
        t0 = b * bar
        if t0 >= seconds:
            break
        ch = prog[b % 4]
        place(mus, strings([hz(root + iv - 12) for iv in ch[:3]] + [hz(root + ch[0] - 24)], bar * 1.4, rng, 1100, 1.4), t0, 0.5, 0.3)
        for k in range(int(rng.integers(1, 4))):
            iv = ch[int(rng.integers(len(ch)))] + 12 * int(rng.integers(1, 3))
            place(mus, bell(hz(root + iv), 3.0), t0 + rng.uniform(0.3, bar - 0.5), float(rng.uniform(0.2, 0.8)), 0.06)
    return mus, dr, root + prog[0][0], prog[0]


def style_cinematic(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    bpm = float(rng.choice([68, 72, 76]))
    beat, root = 60 / bpm, int(rng.choice([57, 60, 62]))
    prog = MIN_PROGS[int(rng.integers(3))] if rng.random() < 0.6 else MAJ_PROGS[int(rng.integers(3))]
    bar = 4 * beat
    for b, sec in enumerate(sections(seconds, bar)):
        ch = prog[b % 4]
        t0 = b * bar
        if t0 >= seconds:
            break
        lift = 0.6 + 0.4 * min(1, t0 / max(1, end_at))      # strings grow toward the end
        place(mus, strings([hz(root + iv - 12) for iv in ch[:3]], bar * 1.2, rng, 900 + 900 * lift, 1.0), t0, 0.5, 0.22 * lift)
        place(mus, strings([hz(root + ch[0] - 24)], bar * 1.2, rng, 500, 0.6), t0, 0.5, 0.25)
        if sec == "break":
            continue
        for k in range(8):   # piano ostinato
            tk = t0 + k * beat / 2
            if tk >= end_at:
                break
            iv = ch[[0, 1, 2, 1, 0, 2, 1, 2][k] % len(ch)] + (12 if sec == "B" else 0)
            place(mus, piano(hz(root + iv), 1.6, rng), tk, 0.35 + 0.3 * (k % 2), 0.16)
        if sec == "A" and b % 2 == 0 and t0 < end_at:
            place(dr, kick(0.9, 40), t0, 0.5, 0.45)
    return mus, dr, root + prog[0][0], prog[0]


def style_guitar(seconds, end_at, rng):
    n = int(seconds * SR)
    mus, dr = np.zeros((n, 2)), np.zeros((n, 2))
    bpm = float(rng.choice([84, 88, 92, 96]))
    beat, root = 60 / bpm, int(rng.choice([52, 55, 57, 59]))
    prog = MAJ_PROGS[int(rng.integers(3))] if rng.random() < 0.5 else MIN_PROGS[int(rng.integers(3))]
    bar = 4 * beat
    order = [0, 2, 1, 2, 3, 2, 1, 2] if rng.random() < 0.5 else [0, 1, 2, 3, 2, 1, 2, 1]
    for b, sec in enumerate(sections(seconds, bar)):
        ch = prog[b % 4]
        t0 = b * bar
        if t0 >= seconds:
            break
        voices = [root + ch[0] - 12] + [root + iv for iv in ch[1:3]] + [root + ch[0] + 12]
        for k in range(8):
            tk = t0 + k * beat / 2
            place(mus, ks(hz(voices[order[k] % len(voices)]), 1.8, rng, 0.2, 0.9975), tk, 0.3 + 0.08 * order[k], 0.2)
        place(mus, strings([hz(root + ch[0] - 24)], bar, rng, 600, 0.25), t0, 0.5, 0.2)
        if sec in ("A", "B") and t0 < end_at:
            for q in range(8):
                place(dr, shaker(rng), t0 + q * beat / 2, 0.65, 0.05 if q % 2 else 0.03)
    return mus, dr, root + prog[0][0], prog[0]


STYLE_FN = {"lofi": style_lofi, "santur": style_santur, "marimba": style_marimba,
            "ambient": style_ambient, "cinematic": style_cinematic, "guitar": style_guitar}


# ---------- mix ----------
def room(x: np.ndarray, rng, size: float = 1.6, mix: float = 0.22) -> np.ndarray:
    m = int(size * SR)
    t = np.arange(m) / SR
    out = np.empty_like(x)
    for c in range(2):
        ir = rng.standard_normal(m) * np.exp(-t * 6.9 / size)
        ir = lowpass(ir, 5000)
        ir /= np.sqrt((ir ** 2).sum())
        out[:, c] = x[:, c] + mix * fftconvolve(x[:, c], ir)[:len(x)]
    return out


def make(seconds: float = 15.0, seed: int = 7, end_at: float = 11.5, style: str | None = None) -> np.ndarray:
    rng = np.random.default_rng(seed)
    style = style or STYLES[seed % len(STYLES)]
    mus, dr, chord_root, chord = STYLE_FN[style](seconds, end_at, rng)
    n = mus.shape[0]
    # final chord on the end card
    if end_at < seconds - 0.5:
        hold = seconds - end_at
        if style == "santur":
            for k, iv in enumerate((0, 7, 12)):
                place(mus, ks(hz(chord_root + iv), hold, rng, 0.9, 0.998), end_at + 0.06 * k, 0.4 + 0.1 * k, 0.25)
        else:
            place(mus, strings([hz(chord_root + iv - 12) for iv in chord[:3]], hold, rng, 1500, 0.05), end_at, 0.5, 0.3)
            place(mus, bell(hz(chord_root + 12), min(3, hold)), end_at, 0.6, 0.12)
        place(dr, kick(1.0, 50), end_at, 0.5, 0.5)
        # gentle duck of the bed in the 0.4 s before the end card = breath
        a, b = int((end_at - 0.4) * SR), int(end_at * SR)
        if 0 < a < b <= n:
            mus[a:b] *= np.linspace(1, 0.6, b - a)[:, None]
    mix = room(mus, rng, 1.8 if style in ("ambient", "cinematic") else 1.2) + dr
    fi, fo = int(0.05 * SR), int(1.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix = np.tanh(mix * 1.4)
    return mix / max(1e-9, np.abs(mix).max()) * 0.85


def duck(bed: np.ndarray, voice: np.ndarray, depth: float = 0.72) -> np.ndarray:
    """Lower the bed while the voice speaks. voice: mono, same rate, any length."""
    v = np.zeros(bed.shape[0])
    v[:min(len(v), len(voice))] = np.abs(voice[:len(v)])
    e = lowpass(lowpass(v, 4), 4)
    e = np.clip(e / (np.percentile(e[e > 1e-4], 90) + 1e-9) if (e > 1e-4).any() else e, 0, 1)
    return bed * (1 - depth * e)[:, None]


def pick_style(avoid_last: int = 3, prefer: list[str] | None = None, seed: int = 0) -> str:
    """Choose a style not used in the last few reels (reads music-log.json)."""
    try:
        used = [r["style"] for r in json.loads(LOG.read_text())][-avoid_last:]
    except Exception:  # noqa: BLE001
        used = []
    pool = [s for s in (prefer or STYLES) if s not in used] or [s for s in STYLES if s not in used] or STYLES
    return pool[seed % len(pool)]


def log_style(post: str, style: str, seed: int) -> None:
    try:
        rows = json.loads(LOG.read_text())
    except Exception:  # noqa: BLE001
        rows = []
    rows = [r for r in rows if r.get("post") != post] + [{"post": post, "style": style, "seed": seed}]
    LOG.write_text(json.dumps(rows, ensure_ascii=False, indent=1))


def save(path: str, audio: np.ndarray) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=15.0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--end", type=float, default=11.5)
    ap.add_argument("--style", choices=STYLES)
    a = ap.parse_args()
    save(a.out, make(a.seconds, a.seed, a.end, a.style))
    print(a.out)
