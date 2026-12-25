"""Turn a human narration recording into per-line voice clips for reel_explain.py.

    python scripts/voice_import.py <folder> <audio file or https URL>

Cleans the audio (high-pass, gentle denoise, loudness), finds where each script line
(explain.json lines[].say or text) is spoken, and writes <folder>/vo/NN.wav + timings.json.
Line boundaries: first by pauses (if the number of pauses matches the number of lines),
otherwise the pause-separated utterances are transcribed (faster-whisper, word timestamps) and
matched to the script in order (each line = 1-3 consecutive utterances; extra utterances, such as a
misread line said again, are skipped, and of two takes of one line the later one wins).
Script source: short.json, else explain.json, else voice.json.
Reports any line whose words were not heard, so a misread line is caught.
"""
import difflib
import json
import pathlib
import re
import subprocess
import sys
import urllib.request
import wave

import numpy as np

SR = 44100
ROOT = pathlib.Path(__file__).resolve().parent.parent


def norm(s):
    s = s.replace("ي", "ی").replace("ك", "ک").replace("‌", "").replace("ٔ", "").replace("ۀ", "ه")
    return re.sub(r"[^\w]", "", s.lower())


def load_audio(src, dst, enhanced=False):
    if src.startswith("http"):
        raw = dst.with_suffix(".src")
        urllib.request.urlretrieve(src, raw)
        src = str(raw)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", str(SR),
                    # owner 2026-12-25: the old chain (denoise twice + hard compression + per-file
                    # loudnorm) damaged the voice. Now: a light touch only; loudness is set once on
                    # the final mix (audio_master.master). afftdn only for recordings not enhanced.
                    "-af", ("highpass=f=70,acompressor=threshold=-24dB:ratio=1.8:attack=15:release=250:makeup=2"
                            if enhanced else
                            "highpass=f=70,afftdn=nf=-40:nr=8,acompressor=threshold=-24dB:ratio=1.8:attack=15:release=250:makeup=2"),
                    str(dst)], check=True)
    with wave.open(str(dst)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x / (np.abs(x).max() + 1e-9) * .7   # peak -3 dBFS; final loudness is set on the mix


def write(p, x):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def to16k(path):
    """faster-whisper wants 16 kHz float32; decode ourselves (its PyAV call breaks on newer av)."""
    with wave.open(str(path)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = int(len(x) * 16000 / SR)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def by_pauses(x, n):
    hop = int(.02 * SR)
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    on = e > max(1e-4, np.percentile(e, 95) * .06)
    segs, start, gap = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap * hop / SR >= .55:
                segs.append((start, i - gap + 1))
                start, gap = None, 0
    if start is not None:
        segs.append((start, len(on)))
    segs = [(a * hop / SR, b * hop / SR) for a, b in segs if (b - a) * hop / SR > .25]
    return segs if n is None or len(segs) == n else None


def by_whisper(path, lines, lang):
    from faster_whisper import WhisperModel
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(to16k(path), language=lang, word_timestamps=True, beam_size=5)
    words = [w for s in segs for w in s.words]
    heard = "".join(norm(w.word) for w in words)
    starts, pos = [], 0
    for w in words:
        starts.append((pos, w.start, w.end))
        pos += len(norm(w.word))
    script = [norm(l) for l in lines]
    full = "".join(script)
    sm = difflib.SequenceMatcher(None, full, heard, autojunk=False)
    mp = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            mp[a + k] = b + k

    def t_at(hpos, end=False):
        best = max((r for r in starts if r[0] <= hpos), key=lambda r: r[0], default=starts[0])
        return best[2] if end else best[1]
    out, c = [], 0
    for i, s in enumerate(script):
        a, b = c, c + len(s) - 1
        c += len(s)
        ha = next((mp[k] for k in range(a, b + 1) if k in mp), None)
        hb = next((mp[k] for k in range(b, a - 1, -1) if k in mp), None)
        cover = sum(1 for k in range(a, b + 1) if k in mp) / max(1, len(s))
        out.append((t_at(ha) if ha is not None else None, t_at(hb, True) if hb is not None else None, round(cover, 2)))
    return out


def by_takes(path, x, lines, lang):
    """Match pause-separated utterances to script lines, skipping retakes and noise."""
    from faster_whisper import WhisperModel
    utts = by_pauses(x, None)
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(to16k(path), language=lang, word_timestamps=True, beam_size=5)
    words = [w for s in segs for w in s.words]
    txt = ["" for _ in utts]
    for w in words:
        mid = (w.start + w.end) / 2
        k = min(range(len(utts)), key=lambda j: 0 if utts[j][0] <= mid <= utts[j][1] else min(abs(mid - utts[j][0]), abs(mid - utts[j][1])))
        txt[k] += norm(w.word)
    script = [norm(l) for l in lines]
    n, M = len(script), len(utts)
    NEG = -1e9
    # best[i][j]: best score with lines[:i] placed in utts[:j]
    best = [[NEG] * (M + 1) for _ in range(n + 1)]
    back = [[None] * (M + 1) for _ in range(n + 1)]
    for j in range(M + 1):
        best[0][j] = 0.0
    for i in range(1, n + 1):
        for j in range(1, M + 1):
            cand = [(best[i][j - 1], ("skip", 1))]
            for span in (1, 2, 3):
                if j - span >= 0 and best[i - 1][j - span] > NEG:
                    r = difflib.SequenceMatcher(None, script[i - 1], "".join(txt[j - span:j]), autojunk=False).ratio()
                    cand.append((best[i - 1][j - span] + r + .02 * j / M, ("take", span)))
            best[i][j], back[i][j] = max(cand, key=lambda c: c[0])
    out, i, j = [None] * n, n, M
    while i > 0 and j > 0:
        kind, span = back[i][j]
        if kind == "skip":
            j -= 1
            continue
        r = difflib.SequenceMatcher(None, script[i - 1], "".join(txt[j - span:j]), autojunk=False).ratio()
        out[i - 1] = (utts[j - span][0], utts[j - 1][1], round(r, 2))
        i, j = i - 1, j - span
    return out


def plausible(segs, lines):
    """A pause split can match the line count by chance (a pause inside one line, two lines said
    without a pause). Accept it only if every segment's length fits its line's length."""
    chars = [max(1, len(norm(s))) for s in lines]
    durs = [b - a for a, b in segs]
    rate = sum(chars) / max(1e-6, sum(durs))
    return all(.5 <= d / (c / rate) <= 1.9 for d, c in zip(durs, chars))


def natural_track(x, lines, vo, pre=.22, post=.4, max_gap=1.3, pause=.45):
    """vo/voice.wav: the chosen takes joined in order with the speaker's own pauses and room tone.
    Consecutive lines said without a long gap are kept as one continuous piece of audio, so no word
    is cut at a line boundary. Retakes and long gaps are skipped (joined with a short room-tone
    pause and 15 ms crossfades). vo/voice.json: each line's start/end inside voice.wav."""
    hop = int(.05 * SR)
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    q = int(np.argmin(np.convolve(e, np.ones(10), "valid")))            # quietest 0.5 s = room tone
    room = x[q * hop:q * hop + int(.5 * SR)].copy()
    room = np.tile(room, 3)[:int(pause * SR)] if len(room) else np.zeros(int(pause * SR), np.float32)
    out, meta, t = [], [], 0.0
    prev_b, prev_joined = None, False
    fade = int(.015 * SR)
    L = sorted(lines, key=lambda r: r["line"])
    for k, r in enumerate(L):
        a = max(0.0, r["start"] - pre)
        if k and prev_b is not None:
            a = max(a, prev_b) if not prev_joined else prev_b       # continuous with the previous piece
        nxt = L[k + 1] if k + 1 < len(L) else None
        joined = nxt is not None and 0 <= nxt["start"] - r["end"] <= max_gap
        b = (nxt["start"] - pre) if joined else min(len(x) / SR, r["end"] + post)
        b = max(b, r["end"])
        seg = x[int(a * SR):int(b * SR)].copy()
        if len(seg) > 2 * fade:
            if not (k and prev_joined):
                seg[:fade] *= np.linspace(0, 1, fade)
            if not joined:
                seg[-fade:] *= np.linspace(1, 0, fade)
        prev_b, prev_joined = b, joined
        meta.append({"line": r["line"], "start": round(t + (r["start"] - a), 3), "end": round(t + (r["end"] - a), 3)})
        out.append(seg)
        t += len(seg) / SR
        if not joined and nxt is not None:
            out.append(room.copy())
            t += len(room) / SR
    y = np.concatenate(out) if out else x
    write(vo / "voice.wav", y)
    (vo / "voice.json").write_text(json.dumps({"lines": meta, "total": round(len(y) / SR, 3)}, indent=1), encoding="utf-8")


def script_lines(folder):
    for name in ("short.json", "explain.json", "voice.json"):
        p = folder / name
        if p.exists():
            sc = json.loads(p.read_text(encoding="utf-8"))
            return [l if isinstance(l, str) else l.get("say", l["text"]) for l in sc["lines"]], sc.get("lang", "fa")
    raise SystemExit("no script (short.json / explain.json / voice.json)")


def main():
    folder = ROOT / sys.argv[1]
    lines, lang = script_lines(folder)
    vo = folder / "vo"
    vo.mkdir(exist_ok=True)
    clean = vo / "narration.wav"
    x = load_audio(sys.argv[2], clean, enhanced="--enhanced" in sys.argv)
    segs = by_pauses(x, len(lines))
    if segs and not plausible(segs, lines):
        print("pause split matches the line count but not the line lengths -> transcribing instead")
        segs = None
    report ={"method": "pauses" if segs else "whisper", "lines": []}
    if segs:
        report["lines"] = [{"line": i, "start": round(a, 2), "end": round(b, 2)} for i, (a, b) in enumerate(segs)]
    else:
        al = by_takes(clean, x, lines, lang)
        if sum(1 for a in al if a is None) > len(lines) // 4:
            al = by_whisper(clean, lines, lang)
        al = [a or (None, None, 0.0) for a in al]
        prev_end = 0.0
        for i, (a, b, cov) in enumerate(al):
            a = a if a is not None else prev_end
            b = b if b is not None and b > a else a + 1.0
            report["lines"].append({"line": i, "start": round(a, 2), "end": round(b, 2), "heard": cov})
            prev_end = b
    t = []
    for r in report["lines"]:
        a, b = int(max(0, r["start"] - .06) * SR), int(min(len(x) / SR, r["end"] + .15) * SR)
        clip = x[a:b].copy()
        f = int(.01 * SR)
        clip[:f] *= np.linspace(0, 1, f)
        clip[-f:] *= np.linspace(1, 0, f)
        write(vo / f"{r['line']:02d}.wav", clip)
        t.append({"line": r["line"], "text": lines[r["line"]], "sec": round(len(clip) / SR, 3)})
    natural_track(x, report["lines"], vo)
    (vo / "timings.json").write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    (vo / "import-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    weak = [r["line"] for r in report["lines"] if r.get("heard", 1) < .6]
    print(f"method={report['method']} lines={len(t)} weak_lines={weak}")
    clean.unlink()


if __name__ == "__main__":
    main()
