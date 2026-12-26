"""見本の画像を、使う方向だけの輪郭ファイルに分ける。修正プログラムには条件ごとの1ファイルしか渡さない。"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ref, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for views in (["front"], ["front", "side"], ["front", "side", "back"]):
    np.savez_compressed(
        out / ("_".join(views) + ".npz"),
        **{v: np.asarray(Image.open(ref / (v + ".png")))[:, :, 3] >= 128 for v in views},
    )
