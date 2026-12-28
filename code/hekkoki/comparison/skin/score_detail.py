"""python score_detail.py 見本 描いたフォルダ 出力.csv : 正面の目元と鼻だけで、見本との色の差(ΔE)と模様の相関を測る。顔用の環境で実行する。"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import features

ref, root, out = (Path(a) for a in sys.argv[1:4])
z = np.load(ref / "landmarks.npz")["front"]
u = np.linalg.norm(z[features.EYE[1]].mean(0) - z[features.EYE[-1]].mean(0))
eyes, lip = z[features.EYE[1] | features.EYE[-1]].mean(0), z[features.LIP]


def lab(path):
    im = np.asarray(Image.open(path).convert("RGB")) / 255.0
    c = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / [0.9505, 1.0, 1.089]
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    a = np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
    return np.stack([ndimage.gaussian_filter(a[..., i], 1.2) for i in range(3)], -1)


nose = np.array([eyes[0], lip[:, 1].min() - u * 0.27])
boxes = {"目元": (eyes[0] - u * 0.95, eyes[0] + u * 0.95, eyes[1] - u * 0.48, eyes[1] + u * 0.30), "鼻": (nose[0] - u * 0.36, nose[0] + u * 0.36, nose[1] - u * 0.22, nose[1] + u * 0.20)}
a = lab(ref / "hair/front.png")
rows = []
for d in sorted(p for p in root.iterdir() if (p / "front.png").exists()):
    b = lab(d / "front.png")
    row = {"stage": d.name}
    for name, (x0, x1, y0, y1) in boxes.items():
        x0, x1, y0, y1 = (int(round(k)) for k in (x0, x1, y0, y1))
        p = a[y0:y1, x0:x1]
        best = min(((np.linalg.norm(p - (q := b[y0 + j : y1 + j, x0 + i : x1 + i]), axis=-1).mean(), float(np.corrcoef(p[..., 0].ravel(), q[..., 0].ravel())[0, 1])) for i in range(-6, 7) for j in range(-6, 7)), key=lambda k: -k[1])
        row[name + "_dE"], row[name + "_相関"] = round(float(best[0]), 2), round(best[1], 3)
    rows.append(row)
    print(row)
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
