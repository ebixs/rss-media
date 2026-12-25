"""Put a licensed music bed under a finished video's voice, softly, as the last step.
Used for YouTube (YouTube Audio Library tracks live in the private repo, so they are mixed in the
session after the public render) and for any re-mix.

    python scripts/add_bed.py <in.mp4> <track.mp3|wav> <out.mp4> [--under -22] [--pause -16]
The voice is the video's current audio; the bed is ducked under it (audio_master.mix_bed), the mix is
mastered to -16 LUFS / -1.5 dBTP (two-pass), the video stream is copied untouched.
"""
import pathlib, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audio_master as A

a = sys.argv[1:]
src, track, out = a[0], a[1], a[2]
under = float(a[a.index("--under") + 1]) if "--under" in a else -22.0
pause = float(a[a.index("--pause") + 1]) if "--pause" in a else -16.0
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", str(A.SR), str(t / "v.wav")], check=True)
    v = A.read_wav(t / "v.wav")
    bed = A.load_bed(track, len(v))
    mix = v + A.mix_bed(v, bed, under, pause)
    A.write_wav(t / "m.wav", np.repeat((mix / max(1.0, np.abs(mix).max() / .95))[:, None], 2, 1))
    A.master(str(t / "m.wav"), str(t / "mm.wav"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", str(t / "mm.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
print("ok", out)
