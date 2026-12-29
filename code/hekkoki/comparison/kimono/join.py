"""python join.py C/kimono 出力先 : 元の体と、肩幅を広げた体の映像を左右に並べ、kimono.webm を作る。Blender環境で実行する。"""

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

work, out, tmp = Path(sys.argv[1]), Path(sys.argv[2]), Path(tempfile.mkdtemp())
names = sorted(p.name for p in (work / "out2-body").glob("m*.png"))
for n, name in enumerate(names):
    a, b = [Image.open(work / f"out2-{k}" / name).convert("RGB") for k in ("body", "wide")]
    both = Image.new("RGB", (a.width * 2, a.height))
    both.paste(a, (0, 0))
    both.paste(b, (a.width, 0))
    both.save(tmp / f"{n:03d}.png")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "12", "-i", str(tmp / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / "kimono.webm")], check=True)
print(len(names), "コマ")
