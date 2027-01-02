"""python eyes.py 画像のフォルダ 画角 [list] : 瞳が真っ黒に描かれたコマを探す(#279)。

長く続けて描くと、途中から瞳の色が抜けて真っ黒になることがある。真っ黒な点(0〜3)が、目の高さに40以上あるコマを数える。
"""

import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BOX = [int(x) for x in os.environ.get("BOX", "144,374,180,560").split(",")]  # 探す範囲(上, 下, 左, 右)
bad, seen = [], 0
for p in sorted(Path(sys.argv[1]).glob(sys.argv[2] + "*.png"), key=lambda q: int(re.findall(r"\d+", q.name)[-1])):
    a = np.asarray(Image.open(p).convert("RGB"))[BOX[0] : BOX[1], BOX[2] : BOX[3]]
    skin = a[..., 0] > 90  # 髪の黒を除くため、左右に肌がある点だけを見る
    left, right = np.maximum.accumulate(skin, 1), np.maximum.accumulate(skin[:, ::-1], 1)[:, ::-1]
    black = (a.max(-1) <= 3) & left & right
    n = 0
    for row in black:  # 左右の目のように、35点以上離れた2つのかたまりがある行だけを数える。笑った口の中の黒は、1つにつながっている
        x = np.flatnonzero(row)
        n += len(x) if len(x) > 1 and np.diff(x).max() > 35 else 0
    seen += 1
    if n >= 40:
        bad.append(int(re.findall(r"\d+", p.name)[-1]))
if len(sys.argv) > 3:  # 描き直しに渡す番号だけを出す
    print(",".join(map(str, bad)))
else:
    print("コマ", seen, "黒い瞳", len(bad), bad[:12], bad[-3:])
