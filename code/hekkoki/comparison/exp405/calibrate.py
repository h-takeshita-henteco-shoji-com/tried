"""体形の係数を抑える強さを、見本を使わずに決める。人体ツールで別の体形と姿勢を作り、斜めの一致で選ぶ。"""

import json
import sys

import numpy as np

from body import FULL, NAMES, g, iou, sampler, silhouette, vertices
from fit import fit

rng = np.random.default_rng(405)
people = []
for _ in range(6):
    skel = rng.standard_normal(61) @ g.skeletal_pca_mapping
    p = {n: float(skel[i]) for i, n in enumerate(NAMES[:61])}
    p |= {f"body_{i:03d}": float(rng.standard_normal()) for i in range(100)}
    for k, (zero, unit, *_ ) in FULL.items():
        if not k.startswith(("skel", "body")):
            p[k] = float(zero + unit * rng.uniform(-1.5, 1.5) * (0.5 if k in ("elbow_out", "head_fwd") else 1))
    p["knee_back"] = abs(p["knee_back"])
    p["elbow_fwd"] = abs(p["elbow_fwd"])
    people.append(p)
out = []
for views in (["front"], ["front", "side"]):
    for prior in (1e-5, 1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        rows = []
        for p in people:
            v = vertices(p)
            S = sampler(v)
            truth = {a: silhouette(v, S, a) for a in ["front", "side", "oblique", "reverse"]}
            h = fit({a: truth[a] for a in views}, "full", {}, prior, max_rounds=12)["rounds"]
            score = lambda row: [iou(silhouette(vertices(row["params"]), S, a), truth[a]) for a in truth]
            rows.append([score(h[0]), score(h[-1])])
        m = np.mean(rows, 0).round(1).tolist()
        out.append({"views": views, "prior": prior, "start": m[0], "end": m[1], "worst_oblique_gain": round(min(b[2] - a[2] for a, b in rows), 1)})
        print(out[-1], flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
