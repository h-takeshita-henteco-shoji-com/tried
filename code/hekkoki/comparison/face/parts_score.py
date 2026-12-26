"""python parts_score.py 嫁の見本のフォルダ 出力.csv 描いた画像のフォルダ : 眉・唇・目を部位ごとに見本と比べる。

顔の向きは、全体の特徴点が最も合うものを選ぶ。大きさと位置は特徴点でそろえ、部位ごとには動かさない。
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
from scipy import ndimage

import features
from fit_photo import observe

ref = Path(sys.argv[1])
obs = observe(ref, ["front", "oblique"])  # eye_score.py からも使う
kw = dict(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD)


def reader(preset):
    m = landmarks.LandmarkModel.from_remote(**kw, preset=preset)
    det = iterative_detector.IterativeDetector(model=m)

    def read(path):
        im = np.asarray(Image.open(path).convert("RGB"))
        box = det.predict_from_image(im)
        if len(box) == 0:  # 顔を検出できない画像は選ばない
            return np.random.default_rng(0).uniform(0, 640, (729, 2))
        return np.asarray(m.predict_from_image(im, roi=m.roi_from_box(box[0])).image_coordinates[0], float)

    return read


def align(xy, view):
    """大きさ・傾き・位置を特徴点でそろえる"""
    o = obs[view]
    use = o["ok"] & ~features.LIP
    s, t = xy[:, 0] + 1j * xy[:, 1], o["uv"][:, 0] + 1j * o["uv"][:, 1]
    sc, tc = s[use].mean(), t[use].mean()
    k = np.vdot(s[use] - sc, t[use] - tc) / np.vdot(s[use] - sc, s[use] - sc)
    return k, tc - k * sc, np.abs((s - sc) * k + tc - t)[use].mean() / 2.07


def warp(a, k, c, shape):
    y, x = np.mgrid[: shape[0], : shape[1]]
    z = ((x + 1j * y) - c) / k
    return ndimage.map_coordinates(a.astype(float), [z.imag, z.real], order=1, mode="constant")


iou = lambda a, b: round(float(100 * (a & b).sum() / max((a | b).sum(), 1)), 1)


def brow_shape(m, unit):
    """左右それぞれの眉の、太さ(目の間隔に対する%)と、内側から外側への傾き(度。外側が下がるとプラス)"""
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2))
    out = []
    size = np.bincount(lab.ravel())[1:]
    mid = np.nonzero(m)[1].mean()
    for i in np.argsort(-size)[:2] + 1:
        y, x = np.nonzero((lab == i) & m)
        if len(x) < 30:
            continue
        sign = 1 if x.mean() > mid else -1
        out.append((100 * len(x) / np.ptp(x) / unit, sign * np.rad2deg(np.arctan(np.polyfit(x, y, 1)[0]))))
    return np.mean(out, 0).round(1).tolist() if out else ["", ""]


def eye_shape(uv, iris, unit, sides=(-1, 1)):
    lid = [np.ptp(uv[features.EYE[s]][np.abs(features.P[features.EYE[s]][:, 2] - features.EZ) < 0.0065], 0) for s in sides]
    wide = np.mean([v[0] for v in lid]) / unit * 100
    return round(wide, 1), round(float(np.mean([200 * v[2] / unit for v in iris.values()])), 1) if iris else ""


if __name__ == "__main__":
    quick, fine = reader(catalog.LandmarkModelPreset.EDGE_XXS), reader(catalog.LandmarkModelPreset.VIT_LARGE)
    target = {v: features.read(ref / "hair" / (v + ".png"), obs[v]["uv"], unit=144.2)[1] for v in obs}
    with open(sys.argv[2], "w") as f:
        w = csv.writer(f)
        w.writerow(["name", "brow_iou_front", "lip_iou_front", "brow_iou_oblique", "lip_iou_oblique", "brow_thick", "brow_tilt", "iris_width", "lip_height"])
        t = target["front"]
        ys = np.nonzero(t["lip"])[0]
        row = ["見本", "", "", "", "", *brow_shape(t["brow"] > 0.3, 144.2), round(200 * np.mean([v[2] for v in t["iris"].values()]) / 144.2, 1), round(100 * np.ptp(ys) / 144.2, 1)]
        w.writerow(row)
        print(row)
        for folder in sorted(x for x in Path(sys.argv[3]).iterdir() if x.is_dir()):
            got = {}
            for view in ("front", "oblique"):
                few = sorted(folder.glob(view + "_*.png"), key=lambda p: align(quick(p), view)[2])[:3]
                path = min(few, key=lambda p: align(fine(p), view)[2])
                xy = fine(path)
                k, c, _ = align(xy, view)
                _, r = features.read(path, xy, unit=144.2 / abs(k))
                shape = target[view]["lip"].shape
                got[view] = (warp(r["brow"], k, c, shape) > 0.3, warp(r["lip"], k, c, shape) > 0.5, r["iris"], abs(k))
            lip = np.nonzero(got["front"][1])[0]
            row = [folder.name, *[x for v in ("front", "oblique") for x in (iou(got[v][0], target[v]["brow"] > 0.3), iou(got[v][1], target[v]["lip"]))], *brow_shape(got["front"][0], 144.2),
                   round(200 * float(np.mean([v[2] for v in got["front"][2].values()])) * got["front"][3] / 144.2, 1) if got["front"][2] else "", round(100 * np.ptp(lip) / 144.2, 1) if len(lip) else ""]
            w.writerow(row)
            print(row, flush=True)
