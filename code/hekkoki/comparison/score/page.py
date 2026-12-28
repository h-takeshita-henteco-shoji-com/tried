"""python page.py C/score C/talk/scene/lines.json assets/score : 採点に使う画像と映像を書き出し、採点画面を作る。Blender環境で実行する。"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

work, lines, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
img = out / "img"
img.mkdir(parents=True, exist_ok=True)


def save(src, name, box=None, width=None, quality=86):
    im = Image.open(src).convert("RGB")
    im = im.crop(box) if box else im
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(img / f"{name}.webp", quality=quality)


VIEWS = ("front", "angle", "side", "back")
for who in ("base", "wide"):
    for v in VIEWS:
        save(work / who / f"stand-{v}.png", f"{who}-stand-{v}", (190, 0, 810, 1150))
    for tag in ("face", "shut", "smile") if who == "base" else ("face",):
        for v in VIEWS[:3]:
            save(work / who / f"{tag}-{v}.png", f"{who}-{tag}-{v}")
for n in range(48):
    save(work / f"base/body{n * 2:03d}.png", f"turn-body{n:02d}", (122, 0, 518, 744), None, 80)
    save(work / f"base/head{n * 2:03d}.png", f"turn-head{n:02d}", None, None, 80)


def movie(pattern, fps, name):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(pattern), "-c:v", "libvpx-vp9", "-crf", "24", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / name)], check=True)


movie(work / "talk/bust%03d.png", lines["fps"], "talk.webm")
movie(work / "bow/angle%03d.png", 24, "bow.webm")
movie(work / "bowwide/angle%03d.png", 24, "bow-wide.webm")
page = (Path(__file__).parent / "view.html").read_text()
(out / "index.html").write_text(page.replace("/*LINES*/[]", json.dumps(lines["lines"], ensure_ascii=False)))
print(sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) // 1024, "KB")
