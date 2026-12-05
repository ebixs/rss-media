"""Turn a human narration recording into per-line voice clips for reel_explain.py.

    python scripts/voice_import.py <folder> <audio file or https URL>

Cleans the audio (high-pass, gentle denoise, loudness), finds where each script line
(explain.json lines[].say or text) is spoken, and writes <folder>/vo/NN.wav + timings.json.
Line boundaries: first by pauses (if the number of pauses matches the number of lines),
otherwise by aligning a faster-whisper transcript (word timestamps) to the script.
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


def load_audio(src, dst):
    if src.startswith("http"):
        raw = dst.with_suffix(".src")
        urllib.request.urlretrieve(src, raw)
        src = str(raw)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", str(SR),
                    "-af", "highpass=f=70,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120,loudnorm=I=-16:TP=-1.5",
                    str(dst)], check=True)
    with wave.open(str(dst)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def write(p, x):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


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
    return segs if len(segs) == n else None


def by_whisper(path, lines, lang):
    from faster_whisper import WhisperModel
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(path), language=lang, word_timestamps=True, beam_size=5)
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


def main():
    folder = ROOT / sys.argv[1]
    sc = json.loads((folder / "explain.json").read_text(encoding="utf-8"))
    lines = [l.get("say", l["text"]) for l in sc["lines"]]
    vo = folder / "vo"
    vo.mkdir(exist_ok=True)
    clean = vo / "narration.wav"
    x = load_audio(sys.argv[2], clean)
    segs = by_pauses(x, len(lines))
    report = {"method": "pauses" if segs else "whisper", "lines": []}
    if segs:
        report["lines"] = [{"line": i, "start": round(a, 2), "end": round(b, 2)} for i, (a, b) in enumerate(segs)]
    else:
        al = by_whisper(clean, lines, sc.get("lang", "fa"))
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
    (vo / "timings.json").write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    (vo / "import-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    weak = [r["line"] for r in report["lines"] if r.get("heard", 1) < .6]
    print(f"method={report['method']} lines={len(t)} weak_lines={weak}")
    clean.unlink()


if __name__ == "__main__":
    main()
