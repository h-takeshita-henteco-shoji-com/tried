"""python detect.py フォルダ... : 各フォルダの hair/ の画像から、729個の特徴点と確からしさを読み取る。"""

import sys
import time
from pathlib import Path

import numpy as np
from gnm.prediction.models import catalog
from gnm.prediction.predictors import landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_numpy
from PIL import Image

m = landmarks.LandmarkModel.from_remote(
    version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD, preset=catalog.LandmarkModelPreset.VIT_LARGE
)
det = iterative_detector.IterativeDetector(model=m)
for folder in map(Path, sys.argv[1:]):
    out = {}
    t = time.time()
    for p in sorted((folder / "hair").glob("*.png")):
        im = np.asarray(Image.open(p).convert("RGB"))
        box = det.predict_from_image(im)
        r = m.predict_from_image(im, roi=m.roi_from_box(box[0]))
        out[p.stem] = np.asarray(r.image_coordinates[0], float)
        out[p.stem + "_sigma"] = np.asarray(r.image_sigmas[0], float).mean(1)
    np.savez_compressed(folder / "landmarks.npz", **out)
    print(folder.name, len(out) // 2, round(time.time() - t, 1), flush=True)
