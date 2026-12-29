"""すべての修正を終えてから実行する。斜めの画像と、見本の立体はここで初めて使う。

python judge.py 見本のフォルダ 結果のフォルダ 出力.csv [名前=頂点.npz(GNM Body)]
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import fit_head as f
from head import MEAN, dense, project, shape

ref, fits, out = map(Path, sys.argv[1:4])
VIEWS = ["front", "side", "oblique", "reverse"]
d = np.load(ref / "body.npz")
cam = json.loads((ref / "camera.json").read_text())
c = np.array(cam["center"])
near = np.linalg.norm(d["v"] - c - [0, 0.08, 0], axis=1) < 0.22
tri = d["f"][near[d["f"]].all(1)]
p = dense(d["v"], tri, 0.0012)
seen = np.zeros(len(p), bool)
for v in VIEWS:  # 髪に隠れず、どこかの向きから見える肌だけを残す
    a = np.deg2rad(cam["angles"][v])
    depth = p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)
    ij = project(p, cam, v).round().astype(int).clip(0, 1023)
    buf = np.full((1024, 1024), 9.0)
    np.minimum.at(buf, (ij[:, 1], ij[:, 0]), depth)
    buf = ndimage.minimum_filter(buf, 5)
    r = f.regions(ref / "hair" / (v + ".png"))
    ok = r["skin"] & ~ndimage.binary_dilation(r["hair"], iterations=4)
    seen |= (depth < buf[ij[:, 1], ij[:, 0]] + 0.004) & ok[ij[:, 1], ij[:, 0]]
eye = np.zeros(len(p), bool)
for x in (-0.029, 0.029):
    eye |= ((p[:, 0] - x) / 0.018) ** 2 + ((p[:, 2] - c[2] - 0.02) / 0.010) ** 2 < 1
face = p[seen & ~eye & (p[:, 2] > 1.305) & (p[:, 1] < c[1] + 0.07)]
print("採点に使う点", len(face), "高さ", face[:, 2].min().round(3), face[:, 2].max().round(3))
np.save(out.with_suffix(".points.npy"), face.astype("f"))
used, cam = f.observe(ref, ["front", "side"])
test, _ = f.observe(ref, ["oblique", "reverse"])
rows = []


def add(name, z, info):
    v = shape(z)
    e = f.distance(face, v)
    h = f.fit(used, cam, 0, center=z, move=False)
    from head import normals, place

    x = place(v, h["pose"])
    n = normals(x)
    marks = []
    for view, o in test.items():
        a = np.deg2rad(cam["angles"][view])
        at = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ [0, -1, 0] + c
        ids = np.flatnonzero(o["ok"] & (np.einsum("ij,ij->i", n[f.MARK], at - x[f.MARK]) > 0))
        marks.append(np.linalg.norm(project(x[f.MARK[ids]], cam, view) - o["uv"][ids], axis=1).mean())
    rows.append([name, "・".join(info.get("used", [])), round(e.mean(), 2), round(np.median(e), 2), round(np.quantile(e, 0.9), 2), *[round(m, 1) for m in marks], info.get("rounds", ""), info.get("seconds", ""), info.get("over_2sd", "")])
    print(rows[-1], flush=True)


for folder in sorted(x for x in fits.iterdir() if x.is_dir()):
    add(folder.name, np.load(folder / "shape.npy"), json.loads((folder / "result.json").read_text()))
for item in sys.argv[4:]:
    name, path = item.split("=", 1)
    b = np.load(path)
    q = b["f"]
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    e = f.distance(face, b["v"], tri=t[b["skin"][t].all(1)], face=b["face"])
    rows.append([name, "", round(e.mean(), 2), round(np.median(e), 2), round(np.quantile(e, 0.9), 2), "", "", "", "", ""])
    print(rows[-1])
with out.open("w") as fp:
    w = csv.writer(fp)
    w.writerow(["name", "used", "surface_mean_mm", "surface_median_mm", "surface_90_mm", "oblique_mark_px", "reverse_mark_px", "rounds", "seconds", "over_2sd"])
    w.writerows(rows)
