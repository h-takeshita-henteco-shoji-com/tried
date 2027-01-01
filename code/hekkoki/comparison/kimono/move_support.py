"""python move_support.py 動作のフォルダ : 床に寝る・起きる動作で、体が支えられているかを全コマで測る(#278)。GNM環境で実行する。

表示するもの(コマは動作の開始から数える)
- 1コマの動きが大きい所。4〜5cmを超えると、急に動いて見える
- 手足が床より下に出た深さ
- 指先は床に着いているのに、手のひらの付け根が浮いているコマ。手で体を支えるときは、手のひら全体を着ける
- 手を着いたまま、床の上を滑っているコマ(1コマに0.5cm以上)
- 重心が「床に近い部分で囲まれた範囲」の外に出たコマと、その距離(cm)。続けて外に出ていると、宙に浮いて見える。歩く1歩のように、片足に移る間は外に出てよい

重心は、体の部分ごとの重さの割合から求めた近似。
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, Delaunay, cKDTree

work = Path(sys.argv[1])
part = np.load(work / "part.npy").astype(str)
body = np.load(work / "body.npy")[json.loads((work / "frames.json").read_text())["start"]:].astype(float)
NEAR = 0.05  # 床に着いているとみなす高さ(m)。体と床の間に、着物の布と、つぶれない肉の分のすき間がある。7.5cmにすると、浮いた左手まで数えて見落とした
SIDE = {"shoulder": 0.015, "arm": 0.027, "elbow": 0.016, "hand": 0.006, "leg": 0.11, "knee": 0.045, "foot": 0.012}
MASS = {"head": 0.08, "hips": 0.16, "spine_1": 0.09, "spine_2": 0.10, "spine_3": 0.13} | {f"{s}_{k}": w for s in ("right", "left") for k, w in SIDE.items()}
where = {k: np.flatnonzero(part == k) for k in MASS if (part == k).any()}


def centre(v):
    """重心の、床の上での位置"""
    return sum(MASS[k] * (v[i].max(0) + v[i].min(0)) / 2 for k, i in where.items())[:2] / sum(MASS[k] for k in where)


step = np.linalg.norm(np.diff(body, axis=0), axis=2)
fast = step.max(1)
print("1コマの動きが大きい所(コマ, cm, 部分)", [(int(f), round(float(fast[f] * 100), 1), str(part[step[f].argmax()])) for f in np.argsort(fast)[::-1][:40:5]])
for name, start in (("右手", "right_hand"), ("左手", "left_hand"), ("右足", ("right_foot", "right_toe")), ("左足", ("left_foot", "left_toe"))):
    low = body[:, [p.startswith(start) for p in part], 2].min(1) * 100
    if low.min() < -0.5:
        print(name, "が床より下に出たコマの数", int((low < -0.5).sum()), "最も深いcm", round(float(low.min()), 1), "そのコマ", int(low.argmin()))
out = []
for f, v in enumerate(body):
    ground, c = v[v[:, 2] < NEAR][:, :2], centre(v)
    if len(ground) < 3 or Delaunay(ground[ConvexHull(ground).vertices]).find_simplex(c) < 0:
        out.append((f, round(float(cKDTree(ground).query(c)[0] * 100), 1) if len(ground) else None))
print("重心が支えの外に出たコマ", len(out), out)
for name, side in (("右手", "right"), ("左手", "left")):
    palm, tips = body[:, part == f"{side}_hand"], body[:, [q.startswith(f"{side}_hand_") and q.endswith("_3") for q in part], 2].min(1)
    wrist = palm[:, np.linalg.norm(palm[0] - body[0][part == f"{side}_elbow"].mean(0), axis=1).argsort()[: palm.shape[1] // 3]]  # 手のひらの、手首に近い側
    down = tips < 0.02
    print(name, "指先だけが着いているコマ", [int(f) for f in np.flatnonzero(down & (wrist[:, :, 2].min(1) > 0.03))])
    print(name, "着いたまま滑っているコマ", [int(f) for f in np.flatnonzero(down[1:] & down[:-1] & (np.linalg.norm(np.diff(palm[:, :, :2].mean(1), axis=0), axis=1) > 0.005))])
