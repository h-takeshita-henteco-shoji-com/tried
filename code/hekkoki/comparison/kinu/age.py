"""python kinu/age.py 元の素材 出力先 深さmm : 肌の画像に残したしわの濃淡から、凹凸を作って足す。

元の素材は swap.py が作ったフォルダ。fold.png は skin/textures.py が FOLD=1 で書き出す、しわのある場所の地図。
深さは、いちばん暗い所のくぼみ(描くときに3倍に強まる前の値)。0なら、色の濃淡だけになる。
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

src, out, depth = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
Image.MAX_IMAGE_PIXELS = None
if out.exists():
    shutil.rmtree(out)
shutil.copytree(src, out, symlinks=True)
tex, maps = out / "skin/gnm/tex3", out / "detail/maps"
blur = ndimage.gaussian_filter
fold = np.asarray(Image.open(tex / "fold.png")).astype(float) / 65535
scale = json.loads((out / "surface/maps/surface.json").read_text())["height_mm"]
lum = np.log(np.asarray(Image.open(tex / "S1hairc.png").convert("L")).astype(float) + 2)
line = np.clip((blur(lum, 2.5) - blur(lum, 28)) / 0.22, -1, 0.5)  # まわりより暗い所を低く、明るい所を少し高くする。1画素は約0.1mm
near = np.clip(blur(fold, 12) * 3, 0, 1)  # しわのある場所だけに効かせる
h = np.asarray(Image.open(maps / "height2.png")).astype(float) / 65535
Image.fromarray((np.clip(h + line * near * depth / scale, 0, 1) * 65535).round().astype("uint16")).save(maps / "height2.png")
print("効かせた画素の割合", round(float((near > 0.3).mean()), 3), "深さmm", depth)
