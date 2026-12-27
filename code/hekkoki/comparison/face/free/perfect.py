"""python perfect.py 出力.csv : 原因の切り分け。検出器の読み取りの代わりに、正解の特徴点を渡すとどこまで近づくか。採点には使わない。"""

import csv
import sys

import numpy as np
from scipy.spatial.transform import Rotation

import fit_any as A
import free as F
import score as S

G = A.load("gnm")
rows = []
for name in ("gnm", "mh"):
    M = F.Mesh(name)
    for who in (4, 5, 6, 7):
        p, obs, pts, n = S.practice(who)
        v = np.load(p / "body.npz")["v"]
        v = v - v.mean(0) + G.mean.mean(0)
        at = A.fit(F.still(G, v), obs, S.FOCAL, skull=0, move=False)["pose"]
        for view, o in obs.items():
            x = (G.mark @ v) @ Rotation.from_rotvec(at[view][:3]).as_matrix().T + at[view][3:]
            o["uv"] = np.stack([512 + S.FOCAL * x[:, 0] / x[:, 1], 512 - S.FOCAL * x[:, 2] / x[:, 1]], 1)
        h = S.numbers(M, obs)
        base = M.shapes(h["z"], h["e"])[0]
        e = [S.surface(M, base, pts)[0]]
        for smooth in (300, 30):
            e.append(S.surface(M, base + M.S @ F.move(M, h, obs, S.FOCAL, p, smooth)[0], pts)[0])
        rows.append([name, who, *[round(float(x), 3) for x in e]])
        print(rows[-1], flush=True)
    print(name, np.mean([r[2:] for r in rows if r[0] == name], 0).round(3))
with open(sys.argv[1], "w") as fp:
    w = csv.writer(fp)
    w.writerow(["model", "face", "P_mm", "V1_smooth300_mm", "V1_smooth30_mm"])
    w.writerows(rows)
