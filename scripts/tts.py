"""Persian voice-over, run on GitHub Actions (the runner has open internet).

    python scripts/tts.py test                 # tts/test.json -> tts/test/<voice>/NN.wav + tts/test/report.json
    python scripts/tts.py post posts/<folder>  # <folder>/voice.json -> <folder>/vo/NN.wav + vo/timings.json

voice.json: {"voice": "edge:en-US-AvaMultilingualNeural" | "piper:gyro", "rate": "+0%", "fallback": "edge:en-US-AvaNeural", "lines": [...]}
(Persian is never TTS: Persian episodes use the owner's recorded voice via voice_import.py.)
The test mode transcribes every clip back with faster-whisper and scores how
much of the text survives (character error rate), so voices can be compared
without listening.
"""
from __future__ import annotations

import asyncio
import json
import re
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".piper"
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/fa/fa_IR/{n}/medium/fa_IR-{n}-medium{ext}"


def to_wav(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", str(dst)], check=True)


def edge(text: str, voice: str, rate: str, dst: Path) -> None:
    import edge_tts
    mp3 = dst.with_suffix(".mp3")
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(mp3)))
    to_wav(mp3, dst)
    mp3.unlink()


def piper_model(name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    onnx = CACHE / f"fa_IR-{name}-medium.onnx"
    for ext in (".onnx", ".onnx.json"):
        p = CACHE / f"fa_IR-{name}-medium{ext}"
        if not p.exists():
            urllib.request.urlretrieve(HF.format(n=name, ext=ext), p)
    card = CACHE / f"{name}-MODEL_CARD"
    if not card.exists():
        try:
            urllib.request.urlretrieve(HF.format(n=name, ext="").rsplit("/", 1)[0] + "/MODEL_CARD", card)
        except Exception as e:  # noqa: BLE001
            card.write_text(f"(no card: {e})")
    return onnx


def piper(text: str, name: str, dst: Path) -> None:
    from piper import PiperVoice
    v = PiperVoice.load(str(piper_model(name)))
    raw = dst.with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w:
        if hasattr(v, "synthesize_wav"):
            v.synthesize_wav(text, w)
        else:
            v.synthesize(text, w)
    to_wav(raw, dst)
    raw.unlink()


def speak(text: str, voice: str, rate: str, dst: Path) -> None:
    kind, name = voice.split(":", 1)
    (edge(text, name, rate, dst) if kind == "edge" else piper(text, name, dst))


def dur(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def norm(s: str) -> str:
    s = s.replace("ي", "ی").replace("ك", "ک").replace("‌", "").replace("ٔ", "").replace("ۀ", "ه")
    return re.sub(r"[^\w]", "", s)


def cer(ref: str, hyp: str) -> float:
    a, b = norm(ref), norm(hyp)
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return round(d[len(b)] / max(1, len(a)), 3)


def test() -> None:
    cfg = json.loads((ROOT / "tts/test.json").read_text())
    voices = [f"edge:{v}" for v in cfg["edge"]] + [f"piper:{v}" for v in cfg["piper"]]
    from faster_whisper import WhisperModel
    asr = WhisperModel("medium", device="cpu", compute_type="int8")
    report = {}
    for voice in voices:
        out = ROOT / "tts/test" / voice.replace(":", "-")
        out.mkdir(parents=True, exist_ok=True)
        rows = []
        for i, line in enumerate(cfg["lines"]):
            p = out / f"{i:02d}.wav"
            try:
                speak(line, voice, "+0%", p)
            except Exception as e:  # noqa: BLE001
                rows.append({"line": i, "error": str(e)[:300]})
                continue
            try:
                raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                     check=True, capture_output=True).stdout
                audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
                segs, _ = asr.transcribe(audio, language="fa", beam_size=5)
                hyp = " ".join(s.text for s in segs).strip()
            except Exception as e:  # noqa: BLE001
                rows.append({"line": i, "sec": round(dur(p), 2), "asr_error": str(e)[:200]})
                continue
            rows.append({"line": i, "sec": round(dur(p), 2), "heard": hyp, "cer": cer(line, hyp)})
        ok = [r["cer"] for r in rows if "cer" in r]
        report[voice] = {"mean_cer": round(sum(ok) / len(ok), 3) if ok else None, "rows": rows}
        print(voice, report[voice]["mean_cer"], flush=True)
    cards = {p.name: p.read_text()[:1500] for p in CACHE.glob("*-MODEL_CARD")} if CACHE.exists() else {}
    (ROOT / "tts/test/report.json").write_text(json.dumps({"voices": report, "cards": cards}, ensure_ascii=False, indent=1))


def post(folder: str) -> None:
    d = ROOT / folder
    cfg = json.loads((d / "voice.json").read_text())
    vo = d / "vo"
    vo.mkdir(exist_ok=True)
    t = []
    for i, line in enumerate(cfg["lines"]):
        p = vo / f"{i:02d}.wav"
        try:
            speak(line, cfg["voice"], cfg.get("rate", "+0%"), p)
        except Exception as ex:  # e.g. a voice the service no longer serves
            if not cfg.get("fallback"):
                raise
            print(f"line {i}: {cfg['voice']} failed ({ex}); using {cfg['fallback']}", flush=True)
            speak(line, cfg["fallback"], cfg.get("rate", "+0%"), p)
        t.append({"line": i, "text": line, "sec": round(dur(p), 3)})
    (vo / "timings.json").write_text(json.dumps(t, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    test() if sys.argv[1] == "test" else post(sys.argv[2])
