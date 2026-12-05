"""Fake 'human' recording for testing voice_import retakes: ep.2 lines read by TTS, 1 s pauses,
line 6 said twice (first take cut short), plus a 1 s noise burst."""
import asyncio, json, pathlib, subprocess, sys
import edge_tts
D = pathlib.Path(__file__).parent
L = json.loads((D.parent.parent / "2026-12-07-esteril" / "voice.json").read_text())["lines"]
seq = []
for i, t in enumerate(L):
    if i == 5:
        seq.append(" ".join(t.split()[:4]))      # misread take, stopped early
    seq.append(t)
async def go():
    parts = []
    for k, t in enumerate(seq):
        p = D / f"p{k:02d}.mp3"
        await edge_tts.Communicate(t, "fa-IR-DilaraNeural").save(str(p))
        parts.append(p)
    return parts
parts = asyncio.run(go())
lst = D / "list.txt"
sil = D / "sil.wav"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "1.1", str(sil)], check=True)
noise = D / "noise.wav"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.6:c=pink:a=0.05", "-ar", "44100", "-ac", "1", str(noise)], check=True)
wavs = []
for k, p in enumerate(parts):
    w = p.with_suffix(".wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(p), "-ar", "44100", "-ac", "1", str(w)], check=True)
    wavs += [w, sil]
    if k == 10:
        wavs += [noise, sil]
lst.write_text("".join(f"file '{w.name}'\n" for w in wavs))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), str(D / "recording.wav")], check=True)
(D / "voice.json").write_text(json.dumps({"lines": L}, ensure_ascii=False))
print("segments", len(wavs) // 2)
