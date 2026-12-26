"""立体の表面どうしの平均距離(mm、身長150cm換算)。面の上に約4mm間隔で点を置いてから測る。

python surface.py 髪なしの見本.npz 出力.csv 名前=頂点.npz ...
"""

import csv
import sys

import numpy as np
from scipy.spatial import cKDTree

from body import g

skin = np.asarray(g.vertex_group_indices("skin_exterior"))
quads = np.asarray(g.quads)
quads = quads[np.isin(quads, skin).all(1)]


def norm(v):
    v = v.astype(float)
    v = v - [(v[:, 0].min() + v[:, 0].max()) / 2, 0, v[:, 2].min()]
    return v / v[:, 2].max()


def dense(v, f, gap=0.0025):
    f = f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    c = v[f]
    n = np.ceil(np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / gap).astype(int).clip(1)
    out = []
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        m = i + j < k
        a, b = (i[m] + 1 / 3) / k, (j[m] + 1 / 3) / k
        out.append(np.einsum("kp,fpd->fkd", np.stack([1 - a - b, a, b], 1), c[n == k]).reshape(-1, 3))
    return np.concatenate(out)


ref = np.load(sys.argv[1])
T = norm(ref["v"])
target = dense(T, ref["f"])
tree = cKDTree(target)


def distance(v):
    # 前後の位置だけは、平均距離が最小になるように合わせる
    s = min(np.arange(-0.05, 0.0501, 0.005), key=lambda s: tree.query(v[skin][::20] + [0, s, 0])[0].mean())
    d = dense(v + [0, s, 0], quads)
    return (tree.query(d[::5])[0].mean() + cKDTree(d).query(target[::5])[0].mean()) / 2 * 1500


# 同じ見本を別の間隔で置き直した点との距離。測り方そのものの誤差に当たる
floor = tree.query(dense(T, ref["f"], 0.0031)[::5])[0].mean() * 1500
with open(sys.argv[2], "w") as f:
    w = csv.writer(f)
    w.writerow(["name", "surface_mm"])
    w.writerow(["見本どうし(測定の誤差)", round(floor, 1)])
    for item in sys.argv[3:]:
        name, path = item.split("=", 1)
        w.writerow([name, round(distance(norm(np.load(path)["v"])), 1)])
