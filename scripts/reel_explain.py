"""«توضیح کامل» explainer reels (45-60 s): a Persian voice-over, one short
subtitle per sentence, and flat vector scenes drawn in SVG that show exactly
what the sentence says (real colours, real devices). Music sits under the
voice and ducks while it speaks. Brand colours only on the end card.

    python scripts/reel_explain.py posts/<folder>          # needs <folder>/vo/ from the tts workflow

<folder>/explain.json:
{
  "seed": 21, "style": null,               # music style; null = pick one not used lately
  "lead": 0.5, "gap": 0.35, "tail": 0.5, "end_secs": 3.2,
  "lines": [{"text": "subtitle", "say": "optional spoken form", "scene": "overview"}, ...],
  "end": {"tag": "پرستار در خانهٔ شما", "phone": "۰۹۱۹۰۴۲۳۴۰۰", "from_line": 14}
}
<folder>/scenes.py defines `html(T) -> str`, returning <section data-scene="id">…</section>
blocks. T has: T["L"][i] = (start, end) of line i in seconds, T["scene"][id] = (start, end),
T["total"], T["end_at"]. Scenes animate with plain CSS animations (absolute delays);
every frame is rendered with all animations paused at an exact time.

The tts workflow makes <folder>/voice.json -> <folder>/vo/NN.wav + vo/timings.json.
`python scripts/reel_explain.py voice posts/<folder>` writes voice.json from explain.json.
"""
from __future__ import annotations

import base64
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import wave

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import music
import audio_master  # noqa: E402

W, H, FPS = 1080, 1920, 30
FONTS = ROOT / "assets" / "fonts"
INK, NAVY = "#1B2430", "#0F2D4A"


def read_wav(p: pathlib.Path) -> np.ndarray:
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
        assert w.getframerate() == music.SR, "voice must be 44.1 kHz"
    return x


def clip(folder: pathlib.Path, i: int) -> np.ndarray:
    """Voice line i with the TTS lead/tail silence trimmed (keeps a short breath)."""
    x = read_wav(folder / "vo" / f"{i:02d}.wav")
    idx = np.where(np.abs(x) > 10 ** (-38 / 20))[0]
    if len(idx) == 0:
        return x
    s, e = max(0, idx[0] - int(0.04 * music.SR)), min(len(x), idx[-1] + int(0.12 * music.SR))
    y = x[s:e].copy()
    f = int(0.01 * music.SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def timeline(sc: dict, folder: pathlib.Path) -> dict:
    nat = None if sc.get("silent") else audio_master.load_voice(folder)
    if nat:                                     # owner's voice as one natural track: keep his rhythm
        lead = sc.get("lead", 0.5)
        L = [(round(lead + a, 3), round(lead + b, 3)) for a, b in nat[1]]
        assert len(L) == len(sc["lines"]), "voice lines != explain lines"
        return _finish(sc, L)
    n_vo = len(list((folder / "vo").glob("[0-9][0-9].wav")))
    assert n_vo == len(sc["lines"]), "voice lines != explain lines"
    t, L = sc.get("lead", 0.5), []
    for i in range(n_vo):
        sec = len(clip(folder, i)) / music.SR
        if sc.get("silent"):                # subtitles only: give the eye a little more time per line
            sec = sec * 1.15 + 0.2
        L.append((round(t, 3), round(t + sec, 3)))
        t += sec + sc.get("gap", 0.35) + sc["lines"][i].get("pause", 0)
    return _finish(sc, L)


def _finish(sc: dict, L: list) -> dict:
    end_line = sc["end"].get("from_line", len(L))
    end_at = L[end_line][0] - 0.2 if end_line < len(L) else L[-1][1] + sc.get("tail", 0.5)
    total = max(L[-1][1] + 0.8, end_at + sc.get("end_secs", 3.2))
    scenes: dict[str, list[float]] = {}
    for i, ln in enumerate(sc["lines"][:end_line]):
        s = scenes.setdefault(ln["scene"], [L[i][0], L[i][1]])
        s[1] = L[i][1]
    ids = list(scenes)
    for k, sid in enumerate(ids):           # each scene runs until the next one starts
        scenes[sid][0] = 0.0 if k == 0 else scenes[sid][0] - 0.15
        scenes[sid][1] = (scenes[ids[k + 1]][0] - 0.15) if k + 1 < len(ids) else end_at
    return {"L": L, "scene": {k: tuple(v) for k, v in scenes.items()}, "total": round(total, 3),
            "end_at": round(end_at, 3), "end_line": end_line}


def page(sc: dict, T: dict, scenes_html: str) -> str:
    subs = []
    for i, ln in enumerate(sc["lines"][:T["end_line"]]):
        s, e = T["L"][i]
        e = min(e + sc.get("gap", 0.35) * 0.8, T["end_at"])
        subs.append(f'<p class="sub{" hook" if ln.get("hook") else ""}" style="animation: sub {e - s:.3f}s linear {s:.3f}s both;"><span>{ln["text"]}</span></p>')
    vis = []
    for sid, (s, e) in T["scene"].items():
        vis.append(f'section[data-scene="{sid}"] {{ animation: scene {e - s:.3f}s linear {s:.3f}s both; }}')
    e = T["end_at"]
    logo = "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "logo.png").read_bytes()).decode()
    end = sc["end"]
    return f"""<!doctype html><html lang="{sc.get("lang", "fa")}" dir="{"ltr" if sc.get("lang", "fa") == "en" else "rtl"}"><head><meta charset="utf-8"><style>
@font-face {{ font-family: V; font-weight: 500; src: url('{(FONTS / "Vazirmatn-Medium.ttf").as_uri()}'); }}
@font-face {{ font-family: V; font-weight: 700; src: url('{(FONTS / "Vazirmatn-Bold.ttf").as_uri()}'); }}
@font-face {{ font-family: V; font-weight: 900; src: url('{(FONTS / "Vazirmatn-Black.ttf").as_uri()}'); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; font-family: V, sans-serif; color: {INK};
  background: {sc.get("bg", "linear-gradient(180deg, #F7F5F0 0%, #EEF1F3 100%)")}; }}
section {{ position: absolute; inset: 0; opacity: 0; }}
section svg {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; overflow: visible; }}
.lab {{ position: absolute; white-space: nowrap; background: #fff; color: {INK}; font-weight: 700; font-size: 40px; padding: 10px 28px;
  border-radius: 40px; box-shadow: 0 6px 18px rgba(27,36,48,.12); }}
.lab.dark {{ background: {INK}; color: #fff; }}
.lab.ok {{ background: #E8F5EC; color: #166534; }}
.lab.bad {{ background: #FDECEC; color: #B42318; }}
.sub {{ position: absolute; left: 70px; right: 70px; top: 1470px; text-align: center; opacity: 0; }}
.sub span {{ display: inline-block; background: rgba(255,255,255,.96); color: {INK}; font-weight: 700; font-size: 50px; line-height: 1.55;
  padding: 22px 40px; border-radius: 34px; box-shadow: 0 10px 30px rgba(27,36,48,.14); text-wrap: balance; }}
.sub.hook span {{ font-weight: 900; font-size: 62px; background: {INK}; color: #fff; }}
.endc {{ position: absolute; inset: 0; background: {end.get("bg", NAVY)}; display: flex; flex-direction: column; align-items: center; justify-content: center;
  animation: endc {T["total"] - e + 1:.3f}s linear {e:.3f}s both; }}
.endc img {{ width: 300px; height: 300px; border-radius: 50%; animation: pop .6s ease {e + .2:.2f}s both; }}
.ename {{ margin-top: 60px; color: #fff; font-weight: 900; font-size: 86px; animation: up .6s ease {e + .5:.2f}s both; }}
.etag {{ margin-top: 16px; color: #C9CCFF; font-weight: 500; font-size: 50px; animation: up .6s ease {e + .7:.2f}s both; }}
.eextra {{ margin: 60px 80px 0; color: #fff; opacity: .92; font-weight: 500; font-size: 42px; line-height: 1.7; text-align: center; animation: up .6s ease {e + 1.3:.2f}s both; }}
.phone {{ margin-top: 70px; padding: 24px 70px; border-radius: 90px; background: #fff; color: {NAVY}; font-weight: 900; font-size: 80px; direction: ltr;
  animation: pop .6s ease {e + 1:.2f}s both; }}
@keyframes scene {{ 0% {{ opacity: 0; }} 1.5% {{ opacity: 1; }} 98.5% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes sub {{ 0% {{ opacity: 0; transform: translateY(14px); }} 6% {{ opacity: 1; transform: none; }} 94% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes endc {{ 0% {{ opacity: 0; }} 8% {{ opacity: 1; }} 100% {{ opacity: 1; }} }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(40px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pop {{ 0% {{ opacity: 0; transform: scale(.8); }} 70% {{ opacity: 1; transform: scale(1.04); }} 100% {{ opacity: 1; transform: none; }} }}
@keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes fadeout {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
{chr(10).join(vis)}
</style></head><body>
{scenes_html}
{''.join(subs)}
<div class="endc">{f'<img src="{logo}" alt="">' if end.get("logo", True) else ""}<p class="ename">{end.get("name", "رامان سلامت سهیل")}</p><p class="etag">{end["tag"]}</p>{f'<p class="phone">{end["phone"]}</p>' if end.get("phone") else ""}{f'<p class="eextra">{end["extra"]}</p>' if end.get("extra") else ""}</div>
</body></html>"""


def soundtrack(sc: dict, T: dict, folder: pathlib.Path, style: str) -> np.ndarray:
    """Owner 2026-12-25: no more code-synthesised music. music = "auto" (default): a licensed calm
    instrumental from music/library (by sc["mood"]) ~22 dB under the voice; "library:<path>": that file;
    "platform": no music in the file (Instagram adds it from its own catalog — needs the account linked
    to a Facebook Page); "synth": the old generator (banned for new posts)."""
    n = int(T["total"] * music.SR)
    mode = sc.get("music", "auto")
    if mode == "auto":
        path, meta = audio_master.pick_track(sc.get("mood"), sc.get("seed", 21))
        if meta:
            (folder / "music.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        mode = f"library:{path}" if path else "platform"
    nat = None if sc.get("silent") else audio_master.load_voice(folder)
    vo = np.zeros(n, np.float32)
    if nat:
        s0 = int(sc.get("lead", 0.5) * music.SR)
        m = min(len(nat[0]), n - s0)
        vo[s0:s0 + m] = nat[0][:m]
    if mode != "synth":
        mix = vo.copy()
        if mode.startswith("library:"):
            bed = audio_master.load_bed(mode.split(":", 1)[1], n)
            mix = vo + (audio_master.mix_bed(vo, bed) if nat else bed * 0.25)
        return np.repeat(mix[:, None], 2, 1)
    for i in range(len(sc["lines"]) if not nat else 0):
        x = clip(folder, i)
        s = int(T["L"][i][0] * music.SR)
        m = min(len(x), n - s)
        vo[s:s + m] += x[:m]
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.92
    bed = music.make(T["total"], sc.get("seed", 21), T["end_at"], style)
    if sc.get("silent"):                    # no narration: music carries the reel, subtitles carry the words
        return bed / max(1e-9, np.abs(bed).max() / 0.9)
    bed = music.duck(bed, vo, 0.75) * 0.12   # owner 2026-12-09: music must stay quietly in the background
    mix = bed + vo[:, None]
    return mix / max(1.0, np.abs(mix).max() / 0.95)


def build(folder: pathlib.Path, out: pathlib.Path) -> dict:
    from playwright.sync_api import sync_playwright
    sc = json.loads((folder / "explain.json").read_text(encoding="utf-8"))
    T = timeline(sc, folder)
    spec = importlib.util.spec_from_file_location("scenes", folder / "scenes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    style = sc.get("style") or music.pick_style(seed=sc.get("seed", 21), prefer=sc.get("prefer"))
    total = T["total"]
    stills = {}
    for sid, (s, e) in T["scene"].items():
        stills[int((s + (e - s) * 0.6) * FPS)] = folder / f"frame-{sid}.jpg"
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "reel.html").write_text(page(sc, T, mod.html(T)), encoding="utf-8")
        music.save(str(t / "raw.wav"), soundtrack(sc, T, folder, style))
        if np.abs(audio_master.read_wav(t / "raw.wav")).max() > 1e-4:
            audio_master.master(str(t / "raw.wav"), str(t / "audio.wav"), -24.0 if sc.get("silent") else -16.0)   # two-pass, linear; music-only reels stay gentle (-24 LUFS, panel rule)
        else:
            (t / "raw.wav").rename(t / "audio.wav")                          # silent: Instagram adds music
        part = out.with_name(out.stem + ".part.mp4")
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
             "-i", str(t / "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
             "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS), "-b:v", "7M", "-maxrate", "9M", "-bufsize", "14M",
             "-ar", "44100", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(part)], stdin=subprocess.PIPE)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg.goto((t / "reel.html").as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            pg.evaluate("document.getAnimations().forEach(a => a.pause())")
            pg.evaluate("document.getAnimations().forEach(a => a.currentTime = 0)")
            pg.wait_for_timeout(200)
            pg.screenshot(type="jpeg")          # warm-up: the very first seek is sometimes not painted
            for f in range(int(round(total * FPS))):
                pg.evaluate(f"document.getAnimations().forEach(a => a.currentTime = {f * 1000 / FPS})")
                shot = pg.screenshot(type="jpeg", quality=92)
                enc.stdin.write(shot)
                if f in stills:
                    stills[f].write_bytes(shot)
            browser.close()
        enc.stdin.close()
        if enc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
        part.replace(out)
    music.log_style(folder.name, style, sc.get("seed", 21))
    return {"total": total, "end_at": T["end_at"], "style": style, "lines": T["L"]}


def write_voice(folder: pathlib.Path, voice: str) -> None:
    sc = json.loads((folder / "explain.json").read_text(encoding="utf-8"))
    lines = [ln.get("say", ln["text"]) for ln in sc["lines"]]
    (folder / "voice.json").write_text(json.dumps({"voice": voice, "rate": sc.get("rate", "+0%"), "lines": lines},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "voice":
        write_voice(ROOT / sys.argv[2], sys.argv[3])
    else:
        d = ROOT / sys.argv[1]
        print(json.dumps(build(d, d / "reel.mp4"), ensure_ascii=False))
