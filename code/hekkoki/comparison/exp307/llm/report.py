"""Use the same alpha threshold as exp307/score.py. Flag cropped views."""

import base64
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
views = ["front", "side", "back", "oblique", "reverse"]


def mask(p):
    return np.asarray(Image.open(p))[:, :, 3] >= 128


data = {}
rows = []
for s in ["role", "scan"]:
    ref = root.parent / s / "reference"
    target = [mask(ref / (v + ".png")) for v in views]
    data[s] = {}
    for m in ["見本", "C", "D", "E", "G", "H", "I", "G+", "H+", "I+"]:
        d = (
            ref
            if m == "見本"
            else (
                root.parent
                if m in ["C", "D"]
                else root.parent / "instant"
                if m == "E"
                else root / ("revised" if "+" in m else "initial")
            )
            / s
            / "03"
            / m[0]
        )
        imgs = []
        scores = []
        for v, t in zip(views, target):
            path = d / (v + ".png")
            a = mask(path)
            assert a.shape == t.shape and a.any()
            clipped = a[[0, -1]].any() or a[:, [0, -1]].any()
            scores.append(
                None
                if clipped
                else round(float(100 * (a & t).sum() / (a | t).sum()), 1)
            )
            imgs.append(base64.b64encode(path.read_bytes()).decode())
        data[s][m] = [imgs, scores]
        rows.append([s, m, *scores])
with (root / "scores.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow(["subject", "method", *views])
    w.writerows(rows)
if (root / "suit").exists():
    data["suit"] = {}
    for key in ["REF", "G", "H", "I"]:
        folder = root / "suit" / key
        imgs = []
        for view in views:
            path = folder / (view + ".png")
            a = mask(path)
            assert a.any() and not a[[0, -1]].any() and not a[:, [0, -1]].any()
            imgs.append(base64.b64encode(path.read_bytes()).decode())
        data["suit"]["見本" if key == "REF" else key] = [imgs, []]
methods = json.loads(Path(__file__).with_name("methods.json").read_text())
if (root / "retest").exists():
    r = root / "retest"
    data["retest"] = {"見本": data["suit"]["見本"]}
    with (r / "scores.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["ID", "method", "input", *views, "output"])
        for k in ["E", "I", "K", "F"]:
            folder = r / "instant/role/03/E" if k == "E" else r / k
            imgs = []
            scores = []
            for v in views:
                path = folder / (v + ".png")
                a = mask(path)
                t = mask(root / "suit/REF" / path.name)
                assert (
                    a.shape == t.shape
                    and a.any()
                    and not a[[0, -1]].any()
                    and not a[:, [0, -1]].any()
                )
                scores.append(round(float(100 * (a & t).sum() / (a | t).sum()), 1))
                imgs.append(base64.b64encode(path.read_bytes()).decode())
            w.writerow(["T-" + k, *methods[k], *scores, folder.relative_to(root)])
            data["retest"][k] = [imgs, scores]
html = Path(__file__).with_name("page.html").read_text()
(root / "index.html").write_text(
    html.replace("/*DATA*/", json.dumps(data)).replace(
        "/*METHODS*/", json.dumps(methods, ensure_ascii=False)
    )
)
