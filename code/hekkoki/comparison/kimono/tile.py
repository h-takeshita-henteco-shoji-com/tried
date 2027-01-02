"""python tile.py 画像のフォルダ 出力.png 列の数 左,上,幅,高さ 名前 名前 … : 描いた連番画像から、同じ範囲を切り出して並べる。Blender環境で実行する。"""

import sys
from pathlib import Path

from PIL import Image

src, out, cols, box = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")]
x, y, w, h = box
names = sys.argv[5:]
sheet = Image.new("RGB", (w * cols, h * -(-len(names) // cols)))
for i, n in enumerate(names):
    sheet.paste(Image.open(src / f"{n}.png").convert("RGB").crop((x, y, x + w, y + h)), (w * (i % cols), h * (i // cols)))
sheet.save(out)
