"""python move_check.py 動作のフォルダ 着物.npz 出力.json : 動作の間、4コマおき(速い動作は2コマおき)に、突き抜け、布の伸び、前の重なり、胸元の開き、帯のすき間、裾の高さ、袖のずれ、帯に入り込んだ袖の点を測る。Blender環境で実行する。

突き抜け、伸び、帯のすき間の測り方は check.py と同じ。すねも、着物で隠れる所として数える。
伸びは、着せた時点で既に伸びている辺があるので、動作の始めの値も残す。
"""

import json
import sys
from pathlib import Path

import bpy  # noqa: F401  mathutils より先に読み込む必要がある
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obi

work, cloth, out = [Path(p).resolve() for p in sys.argv[1:4]]
seq, part, d = np.load(work / "body.npy", mmap_mode="r"), np.load(work / "part.npy"), np.load(cloth)
CHEST = np.load(work / "turn.npz")["chest"]
at, T = json.loads((work / "frames.json").read_text()), np.load(work / "turn.npz")["belt"]
F = np.load(work.parent / "face/F2.npz")["f"]
faces = [[int(i) for i in f if i >= 0] for f in d["faces"]]
x, rest, tag, outer = d["x"], d["rest"], d["tag"], d["outer"]
covered = np.array([any(k in p for k in ("hips", "spine", "shoulder", "arm", "elbow", "leg", "knee")) for p in part])
E = np.array(sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in faces for i in range(len(f))}))
L = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
keep = (L > 0.004) & ~d["band"][E].any(1)
E, L = E[keep], L[keep]
sleeve = tag == "sleeve"
b0 = T[at["settle"] + 20]
belted = ~sleeve & (abs(((x[at["settle"] + 20].astype(float) - b0[:, 3]) @ b0[:, :3])[:, 2] - (obi.LOW + obi.HIGH) / 2) < (obi.HIGH - obi.LOW) / 2 + 0.07)  # 帯を張る布。draw.py と同じく、立ち姿で帯の近くにあるもの
plain = [i for i, q in enumerate(faces) if not sleeve[q].any()]
front = np.array([all(outer[i] for i in f) for f in faces])[plain]
hem = ~sleeve & (-rest[:, 2] > (-rest[:, 2]).max() - 1e-3)
mouth = {s: sleeve & (rest[:, 0] * k > abs(rest[:, 0]).max() - 1e-3) & (rest[:, 2] > -0.21) for s, k in (("right", -1), ("left", 1))}
fold = -rest[:, 2]
edge_ = {s: (tag == "collar") & (rest[:, 1] <= 0) & (outer if s == "left" else ~outer) & (fold > 0.05) & (fold < 0.5) for s in ("right", "left")}
nape = ~sleeve & (rest[:, 1] > 0) & (fold < 0.002) & (abs(rest[:, 0]) < 0.057)
bone = {s: [np.flatnonzero(part == f"{s}_{b}") for b in ("arm", "hand")] for s in ("right", "left")}


def normals(v):
    n = np.zeros_like(v)
    m = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]])
    for i in range(4):
        np.add.at(n, F[:, i], m)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def measure(f):
    v, c = seq[f].astype(float), x[f].astype(float)
    tree, n = BVHTree.FromPolygons([tuple(p) for p in c], faces), normals(v)
    deep, under, where = [], 0, {}
    for i in np.flatnonzero(covered):
        p, q = Vector(v[i]), Vector(n[i])
        inward = tree.ray_cast(p, -q, 0.015)[3]  # 皮膚のすぐ内側に布があれば、体が布を突き抜けている
        if inward is not None:
            deep.append(inward * 1000)
            where[str(part[i])] = where.get(str(part[i]), 0) + 1
        elif tree.ray_cast(p, q, 0.6)[0] is not None:
            under += 1
    b = T[f]
    bare = BVHTree.FromPolygons([tuple(p) for p in c], [faces[i] for i in plain])
    order = []
    for z in np.arange(0.15, 0.86, 0.05):  # 正面(腰の向き)から見て、手前にある布が左の前身頃か
        hit = bare.ray_cast(Vector(b[:, :3] @ [0.0, -1.0, z] + b[:, 3]), Vector(b[:, :3] @ [0, 1, 0]))
        order.append(bool(hit[2] is not None and front[hit[2]]))
    q = (c - b[:, 3]) @ b[:, :3]
    ring, p = obi.band(q[belted]), q[sleeve]  # 描く帯の面(厚さ3.5mm)より内側にある袖の点を数える
    p = p[(p[:, 2] > obi.LOW) & (p[:, 2] < obi.HIGH)]
    row = ring[np.abs(ring[:, 0, 2][None] - p[:, 2:3]).argmin(1)] if len(p) else np.zeros((0, 2, 3))
    mid = ring[..., :2].mean((0, 1))
    way, edge = p[:, :2] - mid, row[..., :2] - mid
    a = np.arctan2(way[:, 0], way[:, 1])
    b_ = np.arctan2(edge[..., 0], edge[..., 1])
    j = np.abs(np.angle(np.exp(1j * (b_ - a[:, None])))).argmin(1) if len(p) else []
    into = (np.linalg.norm(edge[np.arange(len(p)), j], axis=1) + 0.0035 - np.linalg.norm(way, axis=1)) * 1000 if len(p) else np.zeros(0)
    loose = obi.gap(q[belted], obi.band(q[belted])) * 1000
    k = (c - CHEST[f][:, 3]) @ CHEST[f][:, :3]  # 胸がまっすぐ立った向きで、高さ1.20mの左右の襟の間を測る
    sides = [np.median(k[edge_[s] & (abs(k[:, 2] - 1.20) < 0.012), 0]) * 1000 for s in ("right", "left")]
    g = np.linalg.norm(c[E[:, 0]] - c[E[:, 1]], axis=1) / L
    slid = [np.linalg.norm(c[mouth[s]].mean(0) - v[bone[s][1]].mean(0)) * 100 for s in ("right", "left")]
    return {"コマ": f - at["start"], "突き抜けた点": len(deep), "突き抜けの割合%": round(100 * len(deep) / max(under + len(deep), 1), 2), "深さ最大mm": round(max(deep, default=0), 1), "突き抜けた所": where,
            "左が上の割合%": round(100 * np.mean(order)), "胸元の開きmm": round(float(sides[1] - sides[0])), "首の後ろの襟の位置mm": round(float(k[nape, 0].mean() * 1000), 1), "帯のすき間 中央mm": round(float(np.median(loose)), 1), "帯に入り込んだ袖の点": int((into > 0).sum()), "帯への入り込み最大mm": round(float(max(into.max(initial=0), 0)), 1), "伸び95%": round(float(np.percentile(g, 95)), 3), "伸び10%超の辺%": round(float((g > 1.1).mean() * 100), 1),
            "裾の最も低い所cm": round(float(c[hem, 2].min() * 100), 1), "袖口から手の中心までcm(右,左)": [round(float(s), 1) for s in slid]}


picks = sorted({*range(at["start"], at["total"], at.get("step", 4)), *at["scenes"].values(), at["total"] - 1})
R = {f: measure(f) for f in picks}
a, b = x[at["start"]].astype(float), x[-1].astype(float)
off = np.linalg.norm(b - a, axis=1) * 1000
worst = lambda k, pick=max: pick(r[k] for r in R.values())
S = {"動作": at["title"], "測ったコマの数": len(R), "突き抜けの割合%の最大": worst("突き抜けの割合%"), "突き抜けの深さmmの最大": worst("深さ最大mm"), "伸び95%の最大": worst("伸び95%"), "左が上の割合%の最小": worst("左が上の割合%", min), "胸元の開きmm(始め,最大,終わり)": [R[picks[0]]["胸元の開きmm"], worst("胸元の開きmm"), R[picks[-1]]["胸元の開きmm"]], "首の後ろの襟の左右のずれmm(最大,終わり)": [round(max(abs(r["首の後ろの襟の位置mm"] - R[picks[0]]["首の後ろの襟の位置mm"]) for r in R.values()), 1), round(abs(R[picks[-1]]["首の後ろの襟の位置mm"] - R[picks[0]]["首の後ろの襟の位置mm"]), 1)], "帯のすき間mm(始め,最大)": [R[picks[0]]["帯のすき間 中央mm"], worst("帯のすき間 中央mm")], "帯に入り込んだ袖の点の最大": worst("帯に入り込んだ袖の点"), "帯への入り込みmmの最大": worst("帯への入り込み最大mm"), "裾の最も低い所cm": worst("裾の最も低い所cm", min),
     "始めと終わりのずれmm(95%の点)": {k: round(float(np.percentile(off[w], 95)), 1) for k, w in (("襟", tag == "collar"), ("裾", hem), ("袖", sleeve), ("身頃", tag == "body"))}, "計算の秒数": round(float(d["seconds"])), "場面": {k: R[f] for k, f in at["scenes"].items()}, "全コマ": list(R.values()), "設定": json.loads(str(d["setting"]))}
out.write_text(json.dumps(S, indent=1, ensure_ascii=False))
for k, r in S.items():
    if k not in ("全コマ", "設定", "場面"):
        print(k, r)
for k, r in S["場面"].items():
    print(k, r)
