"""python likeness.py 嫁の見本のフォルダ 出力.csv 描いた画像のフォルダ : 描いた画像の特徴点を、見本の特徴点と比べる。

画像は angles.py が顔の向きを変えて描いたもの。大きさ・位置・傾きをそろえてから、ずれをmmで出す。
"""

import csv
import sys
from pathlib import Path

import numpy as np
from gnm.prediction.models import catalog
from gnm.prediction.predictors import landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_numpy
from PIL import Image

from fit_head import MARK
from fit_photo import observe
from head import MEAN

ref = Path(sys.argv[1])
obs = observe(ref, ["front", "side", "oblique"])
# 微笑みの影響を除くため、唇の近くの点は別に数える
p = MEAN[MARK]
mouth = (np.abs(p[:, 0]) < 0.032) & (p[:, 2] > 0.215) & (p[:, 2] < 0.262) & (p[:, 1] < -0.09)
kw = dict(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD)


def reader(preset):
    m = landmarks.LandmarkModel.from_remote(**kw, preset=preset)
    det = iterative_detector.IterativeDetector(model=m)

    def read(path):
        im = np.asarray(Image.open(path).convert("RGB"))
        return np.asarray(m.predict_from_image(im, roi=m.roi_from_box(det.predict_from_image(im)[0])).image_coordinates[0], float)

    return read


def gap(xy, view):
    o = obs[view]
    use = o["ok"] & ~mouth
    s, t = xy[:, 0] + 1j * xy[:, 1], o["uv"][:, 0] + 1j * o["uv"][:, 1]
    sc, tc = s[use].mean(), t[use].mean()
    k = np.vdot(s[use] - sc, t[use] - tc) / np.vdot(s[use] - sc, s[use] - sc)
    e = np.abs((s - sc) * k + tc - t) / 2070 * 1000
    return e[use].mean(), e[o["ok"] & mouth].mean()


quick, fine = reader(catalog.LandmarkModelPreset.EDGE_XXS), reader(catalog.LandmarkModelPreset.VIT_LARGE)
with open(sys.argv[2], "w") as f:
    w = csv.writer(f)
    w.writerow(["name", "front_mm", "side_mm", "oblique_mm", "front_mouth_mm", "front_at", "side_at", "oblique_at"])
    for folder in sorted(x for x in Path(sys.argv[3]).iterdir() if x.is_dir()):
        best = {}
        for view in ("front", "side", "oblique"):
            # 軽い検出器で3つまで絞り、精度の高い検出器で決める
            few = sorted(folder.glob(view + "_*.png"), key=lambda p: gap(quick(p), view)[0])[:3]
            best[view] = min((gap(fine(p), view) + (p.stem,) for p in few), key=lambda x: x[0])
        row = [folder.name, *[round(float(best[v][0]), 2) for v in best], round(float(best["front"][1]), 2), *[best[v][2].split("_", 1)[1] for v in best]]
        w.writerow(row)
        print(row, flush=True)
