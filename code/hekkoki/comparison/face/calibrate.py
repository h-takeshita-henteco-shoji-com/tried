"""抑えの強さを、練習用の顔だけで決める。"""

import json
import os
import sys
from pathlib import Path

import numpy as np

from fit_head import fit, distance, observe, regions
from head import FACE, MEAN, shape

root, ref, out = map(Path, sys.argv[1:4])
hidden = {}
z = np.load(ref / "landmarks.npz")
for v in ("front", "side"):  # 見本で髪に隠れる番号は、練習でも使わない
    h = regions(ref / "hair" / (v + ".png"))["hair"]
    ij = np.clip(z[v].round().astype(int), 0, 1023)
    hidden[v] = h[ij[:, 1], ij[:, 0]]
print("髪に隠れる特徴点", {k: int(x.sum()) for k, x in hidden.items()})
rows = []
people = sorted(p for p in root.glob("*/") if (p / "landmarks.npz").exists())
faces = {}
for p in people:
    t = np.load(p / "body.npz")
    v = t["v"]
    faces[p.name] = v[FACE]
base = {n: distance(f, MEAN).mean() for n, f in faces.items()}
print("同じ顔どうし(測り方の誤差)", round(np.mean([distance(f, np.load(root / n / "body.npz")["v"]).mean() for n, f in faces.items()]), 3))
print("標準の顔", round(np.mean(list(base.values())), 2))
for views in (["front"], ["front", "side"]):
    for prior in (1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1, 1):
        e, sec = [], []
        for p in people:
            obs, cam = observe(p, views, hidden)
            for o in obs.values():  # 髪のある見本に合わせ、額より上の輪郭は使わない
                o["edge"] = o["edge"][o["edge"][:, 1] > 400]
            h = fit(obs, cam, prior)
            e.append(distance(faces[p.name], shape(h["z"])).mean())
            sec.append(h["rows"][-1]["seconds"])
        rows.append({"views": views, "prior": prior, "mm": round(float(np.mean(e)), 3), "worst": round(float(max(e)), 2), "better": int(sum(x < base[p.name] for x, p in zip(e, people))), "seconds": round(float(np.mean(sec)), 1)})
        print(rows[-1], flush=True)
json.dump({"standard_mm": round(float(np.mean(list(base.values()))), 3), "rows": rows}, open(out, "w"), indent=1)
