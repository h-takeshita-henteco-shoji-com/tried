"""python judge_free.py calibration-free.json 出力.csv : 練習用の顔4〜7と、体と同じ見本の顔で採点する。

正解の立体と斜めの画像は、頂点を動かし終えてから使う。
"""

import csv
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

import fit_any as A
import free as F
import score as S

best = json.load(open(sys.argv[1]))


def reference():
    p = S.CACHE / "face/ref"
    pts = np.load(S.CACHE / "face/scores.points.npy").astype(float)
    d = np.load(p / "body.npz")
    n = F.vertex_normals(d["v"], d["f"])[0]
    c = d["v"][d["f"]]
    w = np.array([(a, b, 1 - a - b) for a in (0.1, 0.45, 0.8) for b in (0.1, 0.45, 0.8) if a + b < 1])
    q = np.einsum("kp,fpd->fkd", w, c).reshape(-1, 3)
    qn = np.einsum("kp,fpd->fkd", w, n[d["f"]]).reshape(-1, 3)
    k = cKDTree(q).query(pts)[1]
    return p, A.observe(p, ["front", "side"], 5), pts, qn[k] / np.linalg.norm(qn[k], axis=1, keepdims=True)


def held(M, v, p):
    """使っていない斜め左右のずれ(px)。形は固定し、向きと位置だけを合わせる。"""
    out = []
    for view in ("oblique", "reverse"):
        o = A.observe(p, [view], 5)
        h = A.fit(F.still(M.m, v), o, S.FOCAL, skull=0, move=False)
        out.append(h["last"][view + "_mark_px"])
    return out


rows = []
for name in ("gnm", "mh"):
    M = F.Mesh(name)
    states = S.faces(M)
    for who in (4, 5, 6, 7, "ref"):
        p, obs, pts, n = reference() if who == "ref" else S.practice(who)
        h = S.numbers(M, obs, skull=0.008 if who == "ref" else 0.0)
        base = M.shapes(h["z"], h["e"])[0]
        made = {"P": base}
        for key in [k for k in best[name] if k[0] == "V"]:
            made[key] = base + M.S @ F.move(M, h, obs, S.FOCAL, p, best[name][key]["smooth"], best[name][key]["shade"])[0]
        made["標準"] = M.m.mean
        for key, v in made.items():
            e, a = S.surface(M, v, pts, n)
            b = S.broken(M, base, v, states) if key[0] == "V" else {"face": 0, "blink": 0, "mouth": 0}
            rows.append([name, who, key, round(e, 3), round(a, 2), *held(M, v, p), *b.values()])
            print(rows[-1], flush=True)
        np.savez_compressed(S.CACHE / "face/free" / f"{name}-{who}.npz", tri=M.m.tri, **{k: v.astype("f") for k, v in made.items() if k != "標準"})
with open(sys.argv[2], "w") as fp:
    w = csv.writer(fp)
    w.writerow(["model", "face", "condition", "surface_mm", "normal_deg", "oblique_px", "reverse_px", "flipped_face_percent", "flipped_blink_percent", "flipped_mouth_percent"])
    w.writerows(rows)
for name in ("gnm", "mh"):
    for key in ("標準", "P", *[k for k in best[name] if k[0] == "V"]):
        q = np.array([r[3:] for r in rows if r[0] == name and r[2] == key and r[1] != "ref"], float).mean(0)
        r = next(r[3:] for r in rows if r[0] == name and r[2] == key and r[1] == "ref")
        print(name, key, "練習用4〜7の平均", q.round(3), "体と同じ見本", r)
