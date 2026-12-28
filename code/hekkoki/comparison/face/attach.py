"""作った顔を、GNM Body の体に移す。頭と体は同じ並びの面を持つので、点の対応を使って差し替える。

python attach.py 顔のshape.npy 大きさ(fitのpose[6]) 体のnpz(F2.npz) 出力.npz
"""

import os
import sys

import numpy as np
from gnm.shape import gnm_numpy
from scipy.spatial import cKDTree

from head import FACE, MEAN, QUADS, g, shape

B = gnm_numpy.GNM.from_custom_file(os.environ["G"] + "/gnm_body.npz")
inside = B.vertex_group_mask("head")
qb, qh = np.asarray(B.quads), np.asarray(g.quads)
keep = inside[qb].all(1)
qb, ub = qb[keep], np.asarray(B.quad_uvs_udim, float)[keep]
uh = np.asarray(g.quad_uvs_udim, float)
to = np.full(g.num_vertices, -1)
# 目・歯・舌は、面に貼る画像の座標(UV)が頭と体で共通なので、それで対応させる
part = ~g.vertex_group_mask("skin")[qh].any(1)
gap, k = cKDTree(ub.mean(1)).query(uh[part].mean(1))
turn = np.argmin([np.linalg.norm(np.roll(ub[k], r, 1) - uh[part], axis=2).sum(1) for r in range(4)], 0)
to[qh[part]] = np.stack([np.roll(qb[k], r, 1) for r in range(4)])[turn, np.arange(len(k))]
print("UVの差", gap.max())
# 皮膚は、表情で動く量が同じ点を対応させ、動かない点は面のつながりをたどる
eb, eh = np.asarray(B.expression_basis), np.asarray(g.expression_basis)
mix = np.random.default_rng(0).standard_normal((16, len(eb)))
ids = np.flatnonzero(inside)
kb = np.einsum("ke,evd->vkd", mix, eb[:, ids]).reshape(len(ids), -1)
kh = np.einsum("ke,evd->vkd", mix, eh).reshape(g.num_vertices, -1)
gap, k = cKDTree(kb).query(kh, k=2)
sure = (to < 0) & (gap[:, 0] < 1e-7) & (gap[:, 1] > 1e-5)
to[sure] = ids[k[sure, 0]]
table = {(f[r], f[(r + 1) % 4]): np.roll(f, -r) for f in qb for r in range(4)}
todo = [f for f in qh if (to[f] < 0).any()]
while todo:
    left = []
    for f in todo:
        for r in range(4):
            e = (to[f[r]], to[f[(r + 1) % 4]])
            if min(e) >= 0 and e in table:
                to[np.roll(f, -r)] = table[e]
                break
        else:
            left.append(f)
    if len(left) == len(todo):
        break
    todo = left
same = {tuple(sorted(f)) for f in qb}
diff = np.abs(eb[:, to] - eh).max() * 1000
print("決まらない点", int((to < 0).sum()), "重複", len(to) - len(set(to)), "面の一致", float(np.mean([tuple(sorted(to[f])) in same for f in qh])), "表情の差 最大mm", float(diff))
assert (to >= 0).all() and len(set(to)) == len(to) and diff < 1e-3

d = dict(np.load(sys.argv[3]))
old = d["v"][to]
new = shape(np.load(sys.argv[1]))
if len(sys.argv) > 5:  # 涙袋のふくらみ、または free/ で動かした量
    new = new + np.load(sys.argv[5])["raised"]
new = new * np.exp(float(sys.argv[2]))
a, b = new[FACE], old[FACE]
U, _, Vt = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
new = (new - a.mean(0)) @ R.T + b.mean(0)
# 首の下で元の体に戻す。あごの下から肩にかけて、なめらかに混ぜる
t = np.clip((MEAN[:, 2] - 0.085) / (0.175 - 0.085), 0, 1)
w = (t * t * (3 - 2 * t))[:, None]
v = d["v"].copy()
v[to] = w * new + (1 - w) * old
move = np.linalg.norm(v[to] - old, axis=1)
print("顔の点の移動 平均/最大mm", (move[FACE].mean() * 1000).round(1), (move[FACE].max() * 1000).round(1), "首の下端の移動", (move[MEAN[:, 2] < 0.085].max() * 1000).round(3))
more = {}
x = np.load(sys.argv[5]) if len(sys.argv) > 5 else {}
if "shell_v" in x:  # paint.py が作った髪と、面に貼る画像の座標も、体の座標に移す
    k = np.exp(float(sys.argv[2]))
    go = lambda q: (q * k - a.mean(0)) @ R.T + b.mean(0)
    more = {"shell_v": go(x["shell_v"]), "shell_f": x["shell_f"], "knot_at": go(x["knot"][:3]), "knot_r": x["knot"][3:] * k, "quads": to[x["quads"]], "uv": x["uv"], "iris": x["iris"] * k, "white": x["white"]}
np.savez(sys.argv[4], **{**d, **more, "v": v, "scale": np.exp(float(sys.argv[2])) / 1.0, "turn": R})
