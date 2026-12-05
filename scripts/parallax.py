"""2.5D camera moves on a still: estimates depth (Depth Anything V2 small), then renders a
cinematic move where near things move more than far things (real parallax), with a gentle
light sweep. Runs in GitHub Actions (needs transformers + torch CPU).

    python scripts/parallax.py shots.json out.mp4

shots.json: [{"image": "path.jpg", "secs": 5, "move": "push" | "pan_left" | "pan_right" | "orbit" | "rise",
              "strength": 1.0}]
"""
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

W, H, FPS = 1080, 1920, 30


def depth_of(img):
    from transformers import pipeline
    global PIPE
    try:
        PIPE
    except NameError:
        PIPE = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf")
    d = np.array(PIPE(Image.fromarray(img))["depth"], dtype=np.float32)
    d = cv2.resize(d, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)          # 1 = near
    return cv2.GaussianBlur(d, (0, 0), 3)


def fit(img):
    h, w = img.shape[:2]
    s = max(W * 1.12 / w, H * 1.12 / h)                     # 12% margin for camera travel
    img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(img, (0, 0), 1.2)
    return cv2.addWeighted(img, 1.35, blur, -0.35, 0)        # light unsharp after upscale


def ease(t):
    return t * t * (3 - 2 * t)


def render(shot, write):
    img = cv2.cvtColor(np.array(Image.open(shot["image"]).convert("RGB")), cv2.COLOR_RGB2BGR)
    img = fit(img)
    d = depth_of(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    h, w = img.shape[:2]
    n = int(shot["secs"] * FPS)
    k = shot.get("strength", 1.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    for i in range(n):
        t = ease(i / max(1, n - 1))
        mv = shot["move"]
        dx = {"pan_left": 1, "pan_right": -1, "orbit": np.sin(t * np.pi) * .6}.get(mv, 0) * (t - .5) * 46 * k if mv != "orbit" else np.sin((t - .5) * np.pi) * 40 * k
        dy = -(t - .5) * 34 * k if mv == "rise" else 0
        zoom = 1 + (.07 * t * k if mv in ("push", "orbit", "rise") else .03 * t)
        par = (zoom - 1) * 1.6 + .02
        # inverse map: sample source at position pulled toward centre by zoom, shifted by depth-weighted parallax
        sx = cx + (xx - cx) / (zoom + d * par) - dx * d
        sy = cy + (yy - cy) / (zoom + d * par) - dy * d
        fr = cv2.remap(img, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # soft moving light sweep
        band = np.exp(-((xx - (-.3 + 1.6 * t) * w) ** 2) / (2 * (w * .22) ** 2))[..., None] * .07
        fr = np.clip(fr.astype(np.float32) * (1 + band), 0, 255).astype(np.uint8)
        x0, y0 = (w - W) // 2, (h - H) // 2
        write(fr[y0:y0 + H, x0:x0 + W])


def main():
    shots = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = sys.argv[2]
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    m = int(.5 * FPS)
    tail = []                                                   # last m frames of the previous shot, not yet written
    for si, s in enumerate(shots):
        state = {"i": 0, "buf": []}

        def write(fr, state=state):
            i = state["i"]
            if i < len(tail):                                   # crossfade with the previous shot's tail
                a = (i + 1) / (len(tail) + 1)
                fr = cv2.addWeighted(tail[i], 1 - a, fr, a, 0)
            state["buf"].append(fr)
            if len(state["buf"]) > m:
                p.stdin.write(state["buf"].pop(0).tobytes())
            state["i"] += 1
        render(s, write)
        tail = state["buf"]
        if si == len(shots) - 1:
            for fr in tail:
                p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main()
