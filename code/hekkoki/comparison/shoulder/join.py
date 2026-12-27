"""python join.py 描いた画像のフォルダ 出力先 : 元と直した後の連番画像を左右に並べ、talk.webm と reach.webm を作る。Blender環境で実行する。"""

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])


def pair(name):
    a, b = [Image.open(src / t / f"{name}.png").convert("RGB") for t in ("before", "after")]
    both = Image.new("RGB", (a.width + b.width, a.height))
    both.paste(a, (0, 0))
    both.paste(b, (a.width, 0))
    return both


for name, order in (("talk", [*range(24)] * 2), ("reach", [0] * 8 + [*range(25)] + [24] * 20 + [*range(23, -1, -1)])):
    work = Path(tempfile.mkdtemp())
    frames = {i: pair(f"{name}{i:02d}") for i in set(order)}
    for n, i in enumerate(order):
        frames[i].save(work / f"{n:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(work / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / f"{name}.webm")], check=True)
