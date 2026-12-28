"""すべての修正を終えてから実行する。斜めと、髪なしの見本、胴の厚みはここで初めて使う。"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

VIEWS = ["front", "side", "back", "oblique", "reverse"]
LEVELS = {"bust": 0.72, "waist": 0.62, "hip": 0.52}


def mask(p):
    return np.asarray(Image.open(p))[:, :, 3] >= 128


def scores(folder, ref):
    out = []
    for v in VIEWS:
        a, b = mask(folder / (v + ".png")), mask(ref / (v + ".png"))
        assert a.any()
        if a[[0, -1]].any() or a[:, [0, -1]].any():  # 画面からはみ出した方向は採点しない
            out.append("")
            continue
        out.append(round(float(100 * (a & b).sum() / (a | b).sum()), 1))
    return out


def norm(path):
    v = np.load(path)["v"].astype(float)
    v = v - [(v[:, 0].min() + v[:, 0].max()) / 2, 0, v[:, 2].min()]
    return v / v[:, 2].max()


def depth(v):
    """胴の前後の厚み。身長に対する%。腕を除くため体の中心から左右7%の範囲だけを見る。"""
    out = []
    for z in LEVELS.values():
        p = v[(abs(v[:, 2] - z) < 0.012) & (abs(v[:, 0]) < 0.07)]
        out.append(round(float(np.ptp(p[:, 1]) * 100), 1))
    return out


if __name__ == "__main__":
    hair, bald, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    target = norm(bald / "raw.npz")
    with out.open("w") as f:
        w = csv.writer(f)
        w.writerow(["name", *VIEWS, *["nohair_" + v for v in VIEWS], *["depth_" + k for k in LEVELS]])
        w.writerow(["見本(髪なし)", *[""] * 5, *[""] * 5, *depth(target)])
        for item in sys.argv[4:]:
            name, path = item.split("=", 1)
            p = Path(path)
            v = norm(p / "raw.npz")
            w.writerow([name, *scores(p, hair), *scores(p, bald), *depth(v)])
    print(out.read_text())
