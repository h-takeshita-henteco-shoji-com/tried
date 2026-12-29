"""python calibrate_any.py 練習用のフォルダ 出力.json : 系統ごとに、抑えの強さを練習用の8つの顔で選ぶ。見本は使わない。"""

import json
import sys
from pathlib import Path

import numpy as np

import fit_any as A
from fit_head import distance
from head import FACE, FOCAL

root = Path(sys.argv[1])
people = sorted(p for p in root.glob("*/") if (p / "landmarks.npz").exists())
truth = {p: np.load(p / "body.npz")["v"][FACE] for p in people}
obs = {p: A.observe(p, ["front", "side"], 5) for p in people}
for o in obs.values():  # 見本では髪で見えない、額より上の輪郭は使わない
    for x in o.values():
        x["edge"] = x["edge"][x["edge"][:, 1] > 400]
out = {}
for name in ("gnm", "mhr", "mh"):
    m = A.load(name)
    face = (m.mean[:, 1] < -0.045) & (m.mean[:, 2] > 0.195) & (m.mean[:, 2] < 0.335)
    err = lambda p, v: distance(truth[p], v, tri=m.tri, face=face).mean()
    rows = [{"prior": None, "mm": round(float(np.mean([err(p, m.mean) for p in people])), 3)}]
    for prior in (0.001, 0.003, 0.01, 0.03, 0.1):
        e = [err(p, A.shape(m, A.fit(m, obs[p], FOCAL, prior=prior, prior_face=3 * prior, skull=0)["z"])) for p in people]
        rows.append({"prior": prior, "mm": round(float(np.mean(e)), 3), "worst": round(float(max(e)), 2)})
        print(name, rows[-1], flush=True)
    print(name, "標準", rows[0]["mm"])
    out[name] = rows
json.dump(out, open(sys.argv[2], "w"), indent=1)
