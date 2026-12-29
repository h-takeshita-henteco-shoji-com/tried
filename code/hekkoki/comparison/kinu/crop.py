"""python kinu/crop.py assets/kinu K/face/yome : 見本の絵を、正面・斜め・横に切り分ける。Blender環境のPythonで実行する。

目の間隔が、さよの見本と同じ144画素になるように拡大する。正面だけは、制作者が選んだ候補4の絵(faces-v3.png の左)を使う。
"""

import shutil
import sys
from pathlib import Path

from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])
(out / "hair").mkdir(parents=True, exist_ok=True)
sheet = Image.open(src / "angles-v1.png").convert("RGB")
first = Image.open(src / "faces-v3.png").convert("RGB")
first = first.crop((6, 6, first.width // 3 - 6, first.height - 6)).crop((2, 2, 577, 873))
for name, im, eyes in (("front", first, 140.0), ("front2", sheet.crop((4, 4, 588, 883)), 134.9), ("oblique", sheet.crop((594, 4, 1180, 883)), 134.9), ("side", sheet.crop((1186, 4, 1770, 883)), 134.9)):
    im.resize((round(im.width * 144 / eyes), round(im.height * 144 / eyes)), Image.LANCZOS).save(out / "hair" / f"{name}.png")
shutil.copy(Path(__file__).with_name("hair.json"), out / "hair.json")
