"""Pronunciation check: transcribe each <folder>/vo/NN.wav with faster-whisper and compare to the script.
    python scripts/vo_check.py posts/<folder>
Writes <folder>/vo/check.json: per line CER and the words that were not heard as written."""
import difflib, json, pathlib, sys, wave
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from voice_import import norm, to16k, script_lines
from faster_whisper import WhisperModel

ROOT = pathlib.Path(__file__).resolve().parent.parent
d = ROOT / sys.argv[1]
lines, lang = script_lines(d)
m = WhisperModel("medium", device="cpu", compute_type="int8")
out = []
for i, ref in enumerate(lines):
    p = d / "vo" / f"{i:02d}.wav"
    if not p.exists():
        continue
    segs, _ = m.transcribe(to16k(p), language=lang, beam_size=5)
    hyp = " ".join(s.text.strip() for s in segs)
    r, h = norm(ref), norm(hyp)
    cer = 1 - difflib.SequenceMatcher(None, r, h, autojunk=False).ratio()
    rw, hw = ref.split(), hyp.split()
    miss = [w for w in rw if norm(w) and norm(w) not in h]
    out.append({"line": i, "cer": round(cer, 3), "ref": ref, "heard": hyp, "not_heard": miss})
    print(f"{i:02d} cer={cer:.2f} miss={miss}")
(d / "vo" / "check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
