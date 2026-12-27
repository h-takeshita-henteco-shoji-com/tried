"""python check.py 体の動き.npy C/kimono 着物.npz 出力.json : 体の突き抜け、前の重なり、袖の付き方、帯のすき間、布の伸びを測る。Blender環境で実行する。"""

import json
import sys
from pathlib import Path

import numpy as np
import bpy  # noqa: F401  mathutils より先に読み込む必要がある
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obi

motion, work, cloth, out = [Path(p).resolve() for p in sys.argv[1:5]]
seq, part, d = np.load(motion), np.load(work / "part.npy"), np.load(cloth)
at = json.loads((work / "frames.json").read_text())
T = np.load(work / "turn.npz")["belt"] if (work / "turn.npz").exists() else None
BOW = "down" in at or "talk" in at
if "talk" in at:
    f_ = at["talk"]
    at.update(down=f_, hold=f_ + 24, up=f_ + 100, end=f_ + 200)
SCENES = {"始まり": at["talk"], "腹が鳴る": at["talk"] + 26, "うかがう": at["talk"] + 72, "答える": at["talk"] + 140, "笑いかける": at["talk"] + 228, "背を丸める": at["talk"] + 262, "終わり": at["total"] - 1} if "talk" in at else {"立ち姿": at["down"] - 1, "倒す途中": (at["down"] + at["hold"]) // 2, "倒した所": at["hold"] + 8, "戻す途中": (at["up"] + at["end"]) // 2, "戻った所": at["total"] - 1} if BOW else {"腕を広げた所": at["lower"] - 1, "腕を下ろした所": at["reach"] - 1, "手を伸ばす途中": at["reach"] + 12, "手を伸ばした所": at["back"] - 1, "手を戻した所": at["total"] - 1}
F = np.load(work.parent / "face/F2.npz")["f"]
faces = [[int(i) for i in f if i >= 0] for f in d["faces"]]
x, rest, tag, outer = d["x"], d["rest"], d["tag"], d["outer"]
covered = np.array([any(k in p for k in ("hips", "spine", "shoulder", "arm", "elbow", "leg")) for p in part])
front = np.array([all(outer[i] for i in f) for f in faces])
E = np.array(sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in faces for i in range(len(f))}))
L = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
E, L = E[(L > 0.004) & ~d["band"][E].any(1)], L[(L > 0.004) & ~d["band"][E].any(1)]


def normals(v):
    n = np.zeros_like(v)
    m = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]])
    for i in range(4):
        np.add.at(n, F[:, i], m)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


# 首の付け根には、頭を付けたときに皮膚が折れ重なった点がある。面の向きが元の体から70度以上変わった点は、突き抜けの判定から外す
before = np.load(work.parent / "face/F2.npz")["v"].astype(float)
folded = ((normals(before) * normals(seq[(at["down"] if BOW else at["reach"]) - 1].astype(float))).sum(1) < 0.34) & covered
if BOW:  # お辞儀の体は、neck.py で折れを直してあるので除かない
    folded[:] = False
R = {"折れていて外した皮膚の点": int(folded.sum())}
for name, f in SCENES.items():
    v, c = seq[f].astype(float), x[f].astype(float)
    tree = BVHTree.FromPolygons([tuple(p) for p in c], faces)
    n = normals(v)
    ids = np.flatnonzero(covered & ~folded & (np.linalg.norm(n, axis=1) > 0.5))
    under, deep = 0, []
    for i in ids:
        p, q = Vector(v[i]), Vector(n[i])
        inward = tree.ray_cast(p, -q, 0.015)[3]  # 皮膚のすぐ内側に布があれば、体が布を突き抜けている
        if inward is not None:
            deep.append(inward * 1000)
        elif tree.ray_cast(p, q, 0.6)[0] is not None:
            under += 1
    order = []
    plain = [i for i, q in enumerate(faces) if not any(tag[j] == "sleeve" for j in q)]
    bare = BVHTree.FromPolygons([tuple(p) for p in c], [faces[i] for i in plain])
    for z in np.arange(0.15, 0.56 if BOW else 0.86, 0.05):  # 正面から見て、手前にある布が左の前身頃か
        hit = bare.ray_cast(Vector((0.0, -1.0, z)), Vector((0, 1, 0)))
        order.append(bool(hit[2] is not None and front[plain[hit[2]]]))
    s = tag == "sleeve"
    q = c if T is None else (c - T[f][:, 3]) @ T[f][:, :3]  # 腰がまっすぐ立った向きで測る
    loose = obi.gap(q[~s], obi.band(q[~s])) * 1000
    sunk = []
    for i in np.flatnonzero(["hand" in p for p in part]):  # 手より手前に身頃の布があれば、手が着物に入り込んでいる
        way = bare.ray_cast(Vector(v[i]), Vector((0, -1, 0)), 0.12)[3]
        if way is not None and way > 0.0005:
            sunk.append(way * 1000)
    left = s & (rest[:, 0] > 0)
    wrist = v[[8175]][0]
    g = np.linalg.norm(c[E[:, 0]] - c[E[:, 1]], axis=1) / L
    R[name] = {
        "隠れている点": under,
        "突き抜けた点": len(deep),
        "突き抜けの割合%": round(100 * len(deep) / max(under + len(deep), 1), 2),
        "深さ95%mm": round(float(np.percentile(deep, 95)), 1) if deep else 0,
        "深さ最大mm": round(float(max(deep)), 1) if deep else 0,
        "左が上の高さの割合%": round(100 * np.mean(order)),
        "左袖の下端が手首より低いcm": round(float(wrist[2] - c[left, 2].min()) * 100, 1),
        "左袖口から手首までcm": round(float(np.linalg.norm(c[left & (rest[:, 0] > 0.53) & (rest[:, 2] > -0.02)] - wrist, axis=1).min()) * 100, 1),
        "帯のすき間 中央mm": round(float(np.median(loose)), 1),
        "帯のすき間 95%mm": round(float(np.percentile(loose, 95)), 1),
        "着物に入り込んだ手の点": len(sunk),
        "手の入り込み最大mm": round(max(sunk), 1) if sunk else 0,
        "伸び95%": round(float(np.percentile(g, 95)), 3),
        "伸び10%超の辺%": round(float((g > 1.1).mean() * 100), 2),
    }
if BOW:
    a, b = x[at["down"] - 1].astype(float), x[-1].astype(float)
    move = np.linalg.norm(b - a, axis=1) * 1000
    hem = (tag == "body") & (rest[:, 2] < rest[:, 2].min() + 0.01)
    R["始めと終わりのずれmm"] = {"中央": round(float(np.median(move)), 1), "95%": round(float(np.percentile(move, 95)), 1), "襟の95%": round(float(np.percentile(move[tag == "collar"], 95)), 1), "裾の95%": round(float(np.percentile(move[hem], 95)), 1)}
R["計算の秒数"] = round(float(d["seconds"]))
R["設定"] = json.loads(str(d["setting"]))
out.write_text(json.dumps(R, indent=1, ensure_ascii=False))
for k, r in R.items():
    print(k, r)
