"""修正が終わった後に、各回の数値から斜めの一致率を計算する。修正には使わない。

python rounds.py 見本の画像 405のフォルダ masks   … Blender環境で5方向の輪郭を1ファイルにまとめる
python rounds.py 輪郭ファイル 405のフォルダ score … GNM環境で採点し、描画用の頂点を書き出す
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

src, root = Path(sys.argv[1]), Path(sys.argv[2])
if sys.argv[3] == "masks":
    from PIL import Image

    views = ["front", "side", "back", "oblique", "reverse"]
    np.savez_compressed(sys.argv[4], **{v: np.asarray(Image.open(src / (v + ".png")))[:, :, 3] >= 128 for v in views})
    sys.exit()

from body import g, iou, sampler, silhouette, vertices

t = np.load(src)
S = sampler(vertices({}))
tmp = Path(sys.argv[4])
with (root / "rounds.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow(["condition", "round", *t.files, "objective", "generated", "seconds"])
    for path in sorted((root / "L1").glob("*/rounds.jsonl")):
        for line in path.read_text().splitlines():
            d = json.loads(line)
            v = vertices(d["params"])
            w.writerow([path.parent.name, d["round"], *[round(iou(silhouette(v, S, a), t[a]), 1) for a in t.files], round(d["objective"], 5), d["generated"], d["seconds"]])
            if path.parent.name.endswith("full"):
                p = tmp / path.parent.name
                p.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(p / f"{d['round']:02d}.npz", v=v, f=g.quads)
