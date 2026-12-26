"""Fast layout preview of a short.json before the real render: draws the overlay on the still (no parallax)
near the end of every line and tiles the frames. Uses vo/ timings when present, else estimates them from text length.

    python scripts/short_preview.py youtube/<folder> out.jpg [line,line,...]
"""
import io
import json
import pathlib
import sys
import tempfile
import types

sys.modules.setdefault("cv2", types.ModuleType("cv2"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import short_pro as sp  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

folder, out = sp.ROOT / sys.argv[1], sys.argv[2]
sc = json.loads((folder / "short.json").read_text(encoding="utf-8"))
if not (folder / "vo").exists():
    sp.clip = lambda f, i: np.zeros(int(sp.music.SR * max(2.0, len(sc["lines"][i]["text"]) / 13)))
T = sp.timeline(sc, folder)
# lint: the subtitle card sits at y 1440..1800; anything placed there is hidden behind it
SUB = (1380, 1600)
for sid, scn in sc["scenes"].items():
    for e in scn.get("elements", []):
        ys = [e[k] for k in ("y", "y1", "y2") if isinstance(e.get(k), (int, float))]
        if e.get("type") == "checklist" and ys:
            ys.append(ys[0] + 120 * len(e.get("items", [])))
        if any(SUB[0] < v < SUB[1] for v in ys):
            print(f"WARN hidden under subtitles: scene {sid} {e.get('type')} {e.get('text', '')} y={ys}", file=sys.stderr)
pick = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(T["end_line"])
frames = []
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    h = pathlib.Path(tmp) / "o.html"
    h.write_text(sp.page(sc, T, folder), encoding="utf-8")
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": sp.W, "height": sp.H})
    pg.goto(h.as_uri())
    pg.wait_for_timeout(500)
    for i in pick:
        t = T["L"][i][1] - .35
        sid = sc["lines"][i]["scene"]
        pg.evaluate(f"document.getAnimations().forEach(a => {{ a.pause(); a.currentTime = {t * 1000}; }})")
        ov = Image.open(io.BytesIO(pg.screenshot(type="png", omit_background=True))).convert("RGBA")
        im = Image.open(sp.ROOT / sc["scenes"][sid]["image"]).convert("RGB")
        s = max(sp.W * 1.12 / im.width, sp.H * 1.12 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)))
        x, y = (im.width - sp.W) // 2, (im.height - sp.H) // 2
        im = im.crop((x, y, x + sp.W, y + sp.H)).convert("RGBA")
        im.alpha_composite(ov)
        frames.append(im.convert("RGB").resize((432, 768)))
    br.close()
cols = 5
sheet = Image.new("RGB", (cols * 432, -(-len(frames) // cols) * 768))
for i, f in enumerate(frames):
    sheet.paste(f, (i % cols * 432, i // cols * 768))
sheet.save(out, quality=88)
print(json.dumps({"total": T["total"], "frames": len(frames)}))
