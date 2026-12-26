"""python sheet.py 見本のフォルダ 描いた結果のフォルダ 出力.png : 正面と横を、見本・結果の順に並べる。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ref, res = Path(sys.argv[1]), Path(sys.argv[2])
W = Image.new("RGB", (4 * 540, 850), "#c3cac9")
d = ImageDraw.Draw(W)
for i in range(0, 101, 10):
    y = 50 + 400 + 363.6 - i * 7.2727
    d.line([(0, y), (2160, y)], fill="#9fa9a8")
    d.text((4, y - 12), f"{i}%", fill="#333")
for i, (p, v, n) in enumerate([(ref, "front", "TARGET front"), (res, "front", "RESULT front"), (ref, "side", "TARGET side"), (res, "side", "RESULT side")]):
    m = Image.open(p / (v + ".png")).convert("RGBA")
    W.paste(m, (540 * i, 50), m)
    d.text((540 * i + 200, 15), n, fill="#000", font_size=24)
W.save(sys.argv[3])
