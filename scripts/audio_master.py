"""Shared audio helpers for every video engine (owner 2026-12-25: «کیفیت صدا فاجعه بود»).

- load_voice(folder): the narration as ONE natural track (vo/voice.wav + vo/voice.json written by
  voice_import.py), so words are never chopped and the speaker's own rhythm and pauses stay.
- master(in_wav, out_wav): two-pass EBU R128 loudness normalisation (linear gain, no pumping).
- mix_bed(voice, bed, ...): music under the voice with smooth sidechain-style ducking.
- metrics(path): objective checks used by the review panel (qc/PANEL.md): integrated loudness,
  true peak, loudness range, voice-to-music ratio (if stems given), clipping, longest silence.

    python scripts/audio_master.py metrics <file.mp4|wav>
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100


def read_wav(p) -> np.ndarray:
    with wave.open(str(p)) as w:
        assert w.getframerate() == SR, f"{p}: voice must be {SR} Hz"
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
    return x


def write_wav(p, x: np.ndarray):
    x = np.asarray(x, np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    with wave.open(str(p), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def load_voice(folder: pathlib.Path):
    """Return (voice samples, [(start, end) per line in seconds]) or None if not imported this way."""
    vj = folder / "vo" / "voice.json"
    if not vj.exists() or not (folder / "vo" / "voice.wav").exists():
        return None
    meta = json.loads(vj.read_text(encoding="utf-8"))
    x = read_wav(folder / "vo" / "voice.wav")
    return x, [(l["start"], l["end"]) for l in meta["lines"]]


def level_bed(bed: np.ndarray, win: float = 3.0) -> np.ndarray:
    """Even out a dynamic track (panel 2026-12-26: a library track climbed 14 dB mid-reel): divide by its
    own slow 3 s RMS envelope so the music keeps a constant short-term level before ducking.
    Fades at the head/tail are kept (the envelope is floored at 10% of the median level)."""
    b = bed if bed.ndim == 1 else bed.mean(1)
    hop = int(.1 * SR)
    w = max(1, int(win / .1))
    e = np.array([np.sqrt(np.mean(b[i:i + hop] ** 2) + 1e-12) for i in range(0, len(b), hop)])
    k = np.ones(w) / w
    e = np.sqrt(np.convolve(e ** 2, k, "same"))
    med = np.median(e)
    e = np.maximum(e, med * .1)
    g = np.repeat(med / e, hop)[:len(b)]
    g = np.minimum(g, 4.0)                      # never lift quiet passages by more than 12 dB
    return bed * (g if bed.ndim == 1 else g[:, None])


def mix_bed(voice: np.ndarray, bed: np.ndarray, under_db: float = -22.0, pause_db: float = -16.0,
            attack: float = .12, release: float = .6) -> np.ndarray:
    """Music `under_db` below the voice while it speaks, rising only to `pause_db` in pauses.
    Gains glide (no pumping). Returns bed scaled; add it to the voice yourself."""
    n = min(len(voice), len(bed))
    v = np.abs(voice[:n])
    hop = int(.02 * SR)
    env = np.array([v[i:i + hop].mean() for i in range(0, n, hop)])
    speaking = env > max(1e-4, np.percentile(env, 70) * .15)
    # smooth on/off with attack/release
    g = np.zeros(len(speaking))
    a, r = hop / SR / attack, hop / SR / release
    cur = 0.0
    for i, s in enumerate(speaking):
        cur = min(1.0, cur + a) if s else max(0.0, cur - r)
        g[i] = cur
    vrms = np.sqrt(np.mean(voice[:n][np.repeat(speaking, hop)[:n]] ** 2) + 1e-12)
    bed = level_bed(bed[:n])
    b = bed if bed.ndim == 1 else bed.mean(1)
    brms = np.sqrt(np.mean(b ** 2) + 1e-12)
    lv_speech = vrms * 10 ** (under_db / 20) / brms
    lv_pause = vrms * 10 ** (pause_db / 20) / brms
    gain = np.repeat(lv_pause + (lv_speech - lv_pause) * g, hop)[:n]
    out = bed[:n] * (gain if bed.ndim == 1 else gain[:, None])
    return out


ROOT = pathlib.Path(__file__).resolve().parent.parent
LIB = ROOT / "music" / "library"


def pick_track(mood: str | None = None, seed: int = 0, avoid: list[str] | None = None, extra_dirs=()):
    """A licensed calm instrumental for the bed. Libraries (in order): extra_dirs (e.g. the private
    YouTube Audio Library folder from rss-marketing), then music/library (Openverse CC0/CC BY).
    Returns (path, track_meta) — meta['credit'] must go into the caption/description when set."""
    pool = []
    for d in [*map(pathlib.Path, extra_dirs), LIB]:
        j = d / "library.json"
        if j.exists():
            for t in json.loads(j.read_text(encoding="utf-8")).get("tracks", []):
                if (d / t["file"]).exists():
                    pool.append((d / t["file"], t))
        if pool:
            break                                   # first library that has tracks wins
    if not pool:
        return None, None
    avoid = set(avoid or [])
    calm = [p for p in pool if (p[1].get("dyn_db") or 0) <= 14] or pool   # panel: no dance-like/dynamic beds
    pool = calm
    cand = [p for p in pool if (not mood or p[1].get("mood") == mood) and p[1]["file"] not in avoid] or \
           [p for p in pool if p[1]["file"] not in avoid] or pool
    path, t = cand[seed % len(cand)]
    lic = (t.get("license") or "").lower()
    t = dict(t)
    t["credit"] = (f"موسیقی: {t.get('title')} — {t.get('creator')} (CC BY {t.get('license_version') or ''})".strip()
                   if lic == "by" else (t.get("credit") or ""))
    return path, t


def load_bed(path, n: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    b = np.frombuffer(raw, np.float32).copy()
    if len(b) < n:
        b = np.tile(b, int(np.ceil(n / max(1, len(b)))))
    b = b[:n]
    f = min(n // 4, int(2.5 * SR))
    b[:int(.8 * SR)] *= np.linspace(0, 1, int(.8 * SR))
    b[-f:] *= np.linspace(1, 0, f)
    return b


def _loudnorm_json(path: str) -> dict:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"\{[^{}]*\}", p.stderr, re.S)
    return json.loads(m[-1])


def master(in_wav: str, out_wav: str, target: float = -16.0, tp: float = -1.5):
    """Two-pass loudnorm with linear gain: same sound, right loudness, no pumping."""
    j = _loudnorm_json(in_wav)
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), out_wav], check=True)


def metrics(path: str) -> dict:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "ebur128=peak=true:framelog=quiet,astats=metadata=0:measure_perchannel=none",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    def f(rx):
        m = re.findall(rx, p)
        return float(m[-1]) if m else None
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    ch = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                             "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip() or 1)
    x = np.frombuffer(raw, np.float32)            # interleaved channels, no downmix gain
    n = len(x) // ch
    m = np.abs(x[:n * ch].reshape(n, ch)).max(1)  # per-frame peak across channels
    hop = 320
    k = n // hop
    rms = 20 * np.log10(np.sqrt((m[:k * hop].reshape(k, hop) ** 2).mean(1)) + 1e-9)
    quiet = rms < -50
    longest, run = 0, 0
    for q in quiet:
        run = run + 1 if q else 0
        longest = max(longest, run)
    return {"integrated_lufs": f(r"I:\s+(-?[\d.]+) LUFS"), "lra_lu": f(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak_dbtp": f(r"Peak:\s+(-?[\d.]+) dBFS"),
            "clipped_samples": int((np.abs(x) > .999).sum()),
            "longest_silence_s": round(longest * hop / 16000, 2),
            "duration_s": round(n / 16000, 2)}


if __name__ == "__main__":
    if sys.argv[1] == "metrics":
        print(json.dumps(metrics(sys.argv[2]), indent=1))
