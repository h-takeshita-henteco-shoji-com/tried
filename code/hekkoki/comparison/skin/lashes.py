"""python lashes.py 写した結果のフォルダ(paint) 出力.npz : GNM のまぶたの縁から、まつげの根元と向きを決める。顔用の環境で実行する。

点の番号で記録するので、まばたきでまぶたが動いても、まつげが縁に付いて動く。
"""

import sys

import numpy as np

import heads
from head import QUADS, g

H = heads.load("gnm", sys.argv[1])
v = H.neutral
rim = g.vertex_group_mask("eyelid_thickness")
eye = {s: v[g.vertex_group_mask("pupils") & (np.sign(v[:, 0]) == s)].mean(0) for s in (-1, 1)}
edges = np.unique(np.sort(np.concatenate([QUADS[:, [0, 1]], QUADS[:, [1, 2]], QUADS[:, [2, 3]], QUADS[:, [3, 0]]]), 1), axis=0)
link = [[] for _ in range(len(v))]
for a, b in edges:
    link[a].append(b)
    link[b].append(a)
out = {}
for s, c in eye.items():
    near = np.flatnonzero(rim & (np.linalg.norm(v - c, axis=1) < 0.025))
    # 縁の厚みの中ほどの点から、前の点(肌の側)と奥の点(眼球の側)をたどる
    side = [[j for j in link[i] if not rim[j]] for i in near]
    keep = [k for k, x in enumerate(side) if len(x) >= 2]
    near, side = near[keep], [side[k] for k in keep]
    front = np.array([min(x, key=lambda j: v[j, 1]) for x in side])
    back = np.array([max(x, key=lambda j: v[j, 1]) for x in side])
    x = v[front]
    lo, hi = x[x[:, 0].argmin()], x[x[:, 0].argmax()]
    level = lo[2] + (x[:, 0] - lo[0]) / (hi[0] - lo[0]) * (hi[2] - lo[2])
    for name, sel in (("up", x[:, 2] > level - 0.0002), ("low", x[:, 2] < level - 0.0006)):
        o = np.flatnonzero(sel)[np.argsort(x[sel, 0])]
        out[f"{name}{s}"] = np.stack([front[o], back[o]])
        print(name, s, len(o), "幅mm", (np.ptp(x[o, 0]) * 1000).round(1), "縁の厚みmm", (np.linalg.norm(v[front[o]] - v[back[o]], axis=1).mean() * 1000).round(2))
np.savez(sys.argv[2], neutral=v, **out)
