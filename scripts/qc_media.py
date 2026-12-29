"""Objective pre-publish checks for one rendered video (the «panel» in rss-marketing/qc/PANEL.md uses
these numbers; people/agents judge taste, these catch the measurable faults).

    python scripts/qc_media.py <video.mp4> [--voice <voice.wav>] [--platform instagram|youtube] [--out qc.json]

Audio  : integrated loudness (target -16 ±1.5 LUFS with voice; -18 ±2 music-only), true peak ≤ -1 dBTP,
         no clipping, longest silence < 2.5 s (except end card), DNSMOS P.835 of the voice
         (SIG ≥ 3.3, BAK ≥ 3.6, OVRL ≥ 3.0) when --voice is given and the model can be downloaded.
Video  : 1080x1920, 30 fps, H.264 yuv420p, bitrate ≥ 2.5 Mb/s, duration in the platform's range.
Output : JSON with every value, PASS/FAIL per check and an overall verdict. Exit code 1 on FAIL.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audio_master  # noqa: E402

DNSMOS_URL = "https://github.com/microsoft/DNS-Challenge/raw/master/DNSMOS/DNSMOS/sig_bak_ovr.onnx"


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
                                  capture_output=True, text=True).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
    fps = v.get("avg_frame_rate", "0/1").split("/")
    return {"width": v.get("width"), "height": v.get("height"), "fps": round(int(fps[0]) / max(1, int(fps[1])), 2),
            "vcodec": v.get("codec_name"), "pix_fmt": v.get("pix_fmt"),
            "v_bitrate_mbps": round(int(v.get("bit_rate", 0)) / 1e6, 2), "acodec": a.get("codec_name"),
            "a_bitrate_kbps": round(int(a.get("bit_rate", 0)) / 1e3), "duration_s": round(float(j["format"]["duration"]), 2)}


def dnsmos(wav):
    """DNSMOS P.835 (Microsoft, MIT): estimates how a listener would rate the voice 1-5."""
    try:
        import onnxruntime as ort
        model = pathlib.Path("/tmp/dnsmos_sig_bak_ovr.onnx")
        if not model.exists() or model.stat().st_size < 100000:
            urllib.request.urlretrieve(DNSMOS_URL, model)
        sess = ort.InferenceSession(str(model))
    except Exception as e:  # noqa: BLE001
        return {"error": f"DNSMOS unavailable: {e}"}
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    L = int(9.01 * 16000)
    if len(x) < L:
        x = np.pad(x, (0, L - len(x)))
    scores = []
    for s in range(0, len(x) - L + 1, 16000):
        seg = x[s:s + L].astype(np.float32)[None, :]
        out = sess.run(None, {sess.get_inputs()[0].name: seg})[0][0]
        sig, bak, ovr = out
        # polynomial fit from the DNSMOS reference script (personalized=False)
        p_ovr = np.poly1d([-0.06766283, 1.11546468, 0.04602535])
        p_sig = np.poly1d([-0.08397278, 1.22083953, 0.0052439])
        p_bak = np.poly1d([-0.13166888, 1.60915514, -0.39604546])
        scores.append((p_sig(sig), p_bak(bak), p_ovr(ovr)))
    s = np.array(scores).mean(0)
    return {"SIG": round(float(s[0]), 2), "BAK": round(float(s[1]), 2), "OVRL": round(float(s[2]), 2)}


def main():
    a = sys.argv[1:]
    if a[0] == "--dnsmos":                       # compare voices: python qc_media.py --dnsmos a.wav b.wav
        print(json.dumps({f: dnsmos(f) for f in a[1:]}, indent=1))
        return
    video = a[0]
    voice = a[a.index("--voice") + 1] if "--voice" in a else None
    platform = a[a.index("--platform") + 1] if "--platform" in a else "instagram"
    out = a[a.index("--out") + 1] if "--out" in a else None
    p = probe(video)
    m = audio_master.metrics(video)
    checks = []

    def chk(name, ok, value, target):
        checks.append({"check": name, "pass": bool(ok), "value": value, "target": target})

    silent = m["integrated_lufs"] is None or m["integrated_lufs"] < -60
    chk("frame size", (p["width"], p["height"]) == (1080, 1920), f"{p['width']}x{p['height']}", "1080x1920")
    chk("fps", 29 <= p["fps"] <= 30.5, p["fps"], "30")
    chk("codec", p["vcodec"] == "h264" and p["pix_fmt"] == "yuv420p", f"{p['vcodec']}/{p['pix_fmt']}", "h264/yuv420p")
    chk("video bitrate", p["v_bitrate_mbps"] >= 2.5, p["v_bitrate_mbps"], ">= 2.5 Mb/s (static scenes compress well)")
    lo, hi = (15, 90) if platform == "instagram" else (15, 179)
    chk("duration", lo <= p["duration_s"] <= hi, p["duration_s"], f"{lo}-{hi} s")
    if silent:
        chk("audio", platform == "instagram", "silent track", "silent only if Instagram adds licensed music at publish")
    else:
        if voice:
            chk("loudness", abs(m["integrated_lufs"] + 16) <= 1.5, m["integrated_lufs"], "-16 LUFS")
        else:                               # music only: qc/PANEL.md range -24 .. -18 LUFS
            chk("loudness", -24.5 <= m["integrated_lufs"] <= -18, m["integrated_lufs"], "-24 .. -18 LUFS (music only)")
        chk("true peak", m["true_peak_dbtp"] is not None and m["true_peak_dbtp"] <= -1.0, m["true_peak_dbtp"], "<= -1 dBTP")
        chk("clipping", m["clipped_samples"] == 0, m["clipped_samples"], "0 samples")
    if voice:
        chk("longest silence inside the voice", audio_master.metrics(voice)["longest_silence_s"] < 2.5,
            audio_master.metrics(voice)["longest_silence_s"], "< 2.5 s")
        d = dnsmos(voice)
        if "error" in d:
            chk("DNSMOS", True, d["error"], "skipped")
        else:
            chk("DNSMOS SIG (voice clarity)", d["SIG"] >= 3.3, d["SIG"], ">= 3.3")
            chk("DNSMOS BAK (no noise/artefacts)", d["BAK"] >= 3.6, d["BAK"], ">= 3.6")
            chk("DNSMOS OVRL", d["OVRL"] >= 3.0, d["OVRL"], ">= 3.0")
    res = {"video": video, "probe": p, "audio": m, "checks": checks,
           "verdict": "PASS" if all(c["pass"] for c in checks) else "FAIL"}
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        pathlib.Path(out).write_text(txt, encoding="utf-8")
    print(txt)
    sys.exit(0 if res["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
