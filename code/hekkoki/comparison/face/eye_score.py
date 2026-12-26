"""python eye_score.py 嫁の見本のフォルダ 描いた画像のフォルダ [front|oblique ...] : 目のまわりの明暗の似かた(相関係数)を測る。"""

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import features
from fit_photo import observe
from parts_score import align, reader, warp
from gnm.prediction.models import catalog

ref = Path(sys.argv[1])
obs = observe(ref, ["front", "oblique"])
quick, fine = reader(catalog.LandmarkModelPreset.EDGE_XXS), reader(catalog.LandmarkModelPreset.VIT_LARGE)
SIDE = {"front": (-1, 1), "oblique": (-1,)}  # 斜めは、手前の目だけを比べる
aim = {}
for v in obs:
    im, f = features.read(ref / "hair" / (v + ".png"), obs[v]["uv"], unit=144.2)
    aim[v] = features.eye_detail(im, obs[v]["uv"], f, SIDE[v])
for folder in sorted(x for x in Path(sys.argv[2]).iterdir() if x.is_dir()):
    row = [folder.name]
    for v in sys.argv[3:] or ["front", "oblique"]:
        few = sorted(folder.glob(v + "_*.png"), key=lambda p: align(quick(p), v)[2])[:3]
        path = min(few, key=lambda p: align(fine(p), v)[2])
        xy = fine(path)
        k, c, _ = align(xy, v)
        im, f = features.read(path, xy, unit=144.2 / abs(k))
        d, w = features.eye_detail(im, xy, f, SIDE[v])
        d, w = warp(d, k, c, aim[v][0].shape), warp(w, k, c, aim[v][0].shape)
        w = w * aim[v][1]
        a, b = ndimage.gaussian_filter(aim[v][0], 1.2), ndimage.gaussian_filter(d, 1.2)
        a, b = a - (a * w).sum() / w.sum(), b - (b * w).sum() / w.sum()
        row.append(round(float((a * b * w).sum() / np.sqrt((a * a * w).sum() * (b * b * w).sum())), 3))
    print(row, flush=True)
