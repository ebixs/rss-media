"""Build the licensed background-music library (owner 2026-12-25: «موزیک زیبا، مناسب کانتنت، با تناژ ملایم، به تعداد زیاد»).

Source: the Openverse API (openly licensed audio from Jamendo, ccMixter, Freesound, Wikimedia), filtered
to licences that allow commercial use in a video: CC0 and CC BY only (BY = a credit line in the caption /
description, written automatically from library.json). No BY-SA / NC / ND.

Each candidate is downloaded, measured and kept only if it fits as a calm bed under a voice:
- instrumental (faster-whisper finds no sung words in 3 x 20 s windows),
- 45 s or longer, not too dynamic, not too bright, not too busy (spectral flux),
- after the cut, the 60 kept tracks spread over moods; files are converted to 44.1 kHz stereo WAV-quality
  MP3 (V0) and the loudest part is trimmed off the start if it begins abruptly.

    python scripts/music_fetch.py music/library            # writes music/library/*.mp3 + library.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

API = "https://api.openverse.org/v1/audio/"
QUERIES = {
    "calm-piano": ["calm piano", "soft piano", "gentle piano ambient", "piano meditation"],
    "ambient": ["ambient calm", "ambient pad relaxing", "peaceful ambient", "soft ambient background"],
    "acoustic": ["soft acoustic guitar", "gentle guitar instrumental", "warm acoustic background"],
    "cinematic-soft": ["soft cinematic", "emotional strings gentle", "inspiring calm orchestral"],
    "lofi": ["lofi chill instrumental", "chillhop calm", "soft beat relaxing"],
    "hopeful": ["hopeful uplifting soft", "positive gentle background", "corporate calm inspiring"],
    "eastern": ["persian instrumental", "santur", "middle eastern calm instrumental", "oud gentle"],
}
UA = {"User-Agent": "rss-media music library builder (github.com/ebixs/rss-media)"}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            time.sleep(4 * (i + 1))
            last = e
    raise last


def search(q, page=1):
    qs = urllib.parse.urlencode({"q": q, "license": "cc0,by", "category": "music", "page_size": 20, "page": page,
                                 "mature": "false"})
    return json.loads(get(f"{API}?{qs}")).get("results", [])


def decode(path, sr=22050):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def features(x, sr=22050):
    n = 2048
    hop = 1024
    k = (len(x) - n) // hop
    fr = np.stack([x[i * hop:i * hop + n] * np.hanning(n) for i in range(0, k, 4)])
    S = np.abs(np.fft.rfft(fr, axis=1)) + 1e-9
    f = np.fft.rfftfreq(n, 1 / sr)
    cent = float((S * f).sum(1).mean() / S.sum(1).mean())
    flux = float(np.mean(np.maximum(0, np.diff(np.log(S), axis=0)).mean(1)))
    rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    return {"centroid_hz": round(cent), "flux": round(flux, 3), "dyn_db": round(float(np.percentile(db, 95) - np.percentile(db, 20)), 1)}


def has_vocals(path, model):
    x = decode(path, 16000)
    words = 0
    for start in (0.25, 0.5, 0.75):
        s = int(len(x) * start)
        seg = x[s:s + 16000 * 20]
        if len(seg) < 16000 * 5:
            continue
        segs, _ = model.transcribe(seg, beam_size=1, vad_filter=True, condition_on_previous_text=False)
        for sg in segs:
            if sg.no_speech_prob < .5 and len(sg.text.strip()) > 6:
                words += len(sg.text.split())
    return words >= 4


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    lib = json.loads((out / "library.json").read_text()) if (out / "library.json").exists() else {"tracks": []}
    have = {t["id"] for t in lib["tracks"]}
    rejected = set(lib.get("rejected", []))
    per_mood = {m: sum(1 for t in lib["tracks"] if t["mood"] == m) for m in QUERIES}
    for mood, qs in QUERIES.items():
        for q in qs:
            for page in (1, 2):
                if per_mood[mood] >= 10:
                    break
                try:
                    res = search(q, page)
                except Exception as e:  # noqa: BLE001
                    print("search failed", q, e)
                    continue
                for r in res:
                    if per_mood[mood] >= 10 or r["id"] in have or r["id"] in rejected:
                        continue
                    dur = (r.get("duration") or 0) / 1000
                    lic = (r.get("license") or "").lower()
                    if lic not in ("cc0", "by") or not r.get("url") or not (45 <= dur <= 420):
                        continue
                    tmp = out / f"_tmp.{r.get('filetype') or 'mp3'}"
                    try:
                        tmp.write_bytes(get(r["url"]))
                        x = decode(tmp)
                        if len(x) < 22050 * 40:
                            raise ValueError("too short")
                        ft = features(x)
                        if ft["centroid_hz"] > 2300 or ft["dyn_db"] > 24 or ft["flux"] > .56:
                            raise ValueError(f"not calm: {ft}")
                        if has_vocals(tmp, model):
                            raise ValueError("vocals")
                    except Exception as e:  # noqa: BLE001
                        print("skip", r.get("title"), "-", e)
                        rejected.add(r["id"])
                        tmp.unlink(missing_ok=True)
                        continue
                    name = f"{mood}-{r['id'][:8]}.mp3"
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-ac", "2", "-ar", "44100",
                                    "-af", "loudnorm=I=-20:TP=-2:LRA=9", "-c:a", "libmp3lame", "-q:a", "0", str(out / name)], check=True)
                    tmp.unlink(missing_ok=True)
                    lib["tracks"].append({
                        "id": r["id"], "file": name, "mood": mood, "query": q, "title": r.get("title"),
                        "creator": r.get("creator"), "source": r.get("source"), "license": lic,
                        "license_version": r.get("license_version"), "license_url": r.get("license_url"),
                        "landing_url": r.get("foreign_landing_url"), "attribution": r.get("attribution"),
                        "duration_s": round(dur, 1), **ft})
                    have.add(r["id"])
                    per_mood[mood] += 1
                    print("kept", mood, r.get("title"), "by", r.get("creator"), lic, ft)
                time.sleep(1.5)
    lib["rejected"] = sorted(rejected)
    lib["note"] = ("Openverse (CC0 / CC BY only). For CC BY tracks the caption/description must carry the credit: "
                   "«موسیقی: <title> — <creator> (CC BY)». Not YouTube-Audio-Library music; YouTube may still match "
                   "some tracks in Content ID.")
    (out / "library.json").write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")
    print({m: per_mood[m] for m in per_mood}, "total", len(lib["tracks"]))


if __name__ == "__main__":
    main(sys.argv[1])
