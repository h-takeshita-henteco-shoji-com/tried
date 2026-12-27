"""python touch.py 体のフォルダ 着物.npz 出力.json : 手と着物(帯を含む)、左手と右手のすき間と、裾の床からの高さを、お辞儀の全コマで測る。Blender環境で実行する。

すき間は、皮膚の点から見て真後ろ(体の側)にある面までの距離。負なら食い込み。手ごとに最も近い点の値を残す。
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
at = json.loads((work / "frames.json").read_text())
F = np.load(work.parent / "face/F2.npz")["f"]
quads = [[int(i) for i in f if i >= 0] for f in d["faces"] if not (d["tag"][f[f >= 0]] == "sleeve").any()]
X, free = d["x"], d["tag"] != "sleeve"
BELT = np.load(work / "turn.npz")["belt"]
low = (d["tag"] != "sleeve") & (-d["rest"][:, 2] > (-d["rest"][:, 2]).max() - 1e-3)
ids = {s: np.flatnonzero([p.startswith(s + "_hand") for p in part]) for s in ("right", "left")}
hand_faces = [tuple(int(i) for i in f) for f in F if np.isin(f, ids["right"]).all()]


def nearest(tree, points):
    """手前から面へ下ろした線で、面までの距離を測る"""
    best = []
    for p in points:
        hit = tree.ray_cast(Vector((p[0], p[1] - 0.20, p[2])), Vector((0, 1, 0)), 0.45)[3]
        if hit is not None:
            best.append(hit - 0.20)
    return min(best) * 1000 if best else None


rows = []
for f in range(at["down"] - 14, at["total"]):
    v, c = seq[f].astype(float), X[f].astype(float)
    robe = BVHTree.FromPolygons([tuple(p) for p in c], quads)
    b = BELT[f]  # 帯の表面。draw.py と同じく、厚さ3.5mmで外へ張る
    ring = obi.band((c[free] - b[:, 3]) @ b[:, :3], more=0.0012 + 0.0035) @ b[:, :3].T + b[:, 3]
    m, n = ring.shape[:2]
    sash = BVHTree.FromPolygons([tuple(p) for p in ring.reshape(-1, 3)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)])
    near = lambda p: min([x for x in (nearest(robe, p), nearest(sash, p)) if x is not None], default=None)
    right = BVHTree.FromPolygons([tuple(p) for p in v], hand_faces)
    l_cloth, l_hand = near(v[ids["left"]][::3]), nearest(right, v[ids["left"]][::3])
    rows.append([f, near(v[ids["right"]][::3]), l_cloth, l_hand, c[low, 2].min() * 100])
R = np.array([[np.nan if x is None else x for x in r] for r in rows])
name = {"右手と着物mm": R[:, 1], "左手と着物mm": R[:, 2], "左手と右手mm": R[:, 3], "裾の最も低い所の高さcm": R[:, 4]}
S = {k: {"最小": round(float(np.nanmin(x)), 1), "中央": round(float(np.nanmedian(x)), 1), "最大": round(float(np.nanmax(x)), 1)} for k, x in name.items()}
out.write_text(json.dumps({"コマ": len(R), **S}, indent=1, ensure_ascii=False))
print(json.dumps(S, ensure_ascii=False))
