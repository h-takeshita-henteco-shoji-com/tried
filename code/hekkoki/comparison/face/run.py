"""python run.py 見本のフォルダ 出力先 : 自動推定と反復修正を行う。斜めは開かない。"""

import json
import sys
import time
from pathlib import Path

import numpy as np
from gnm.prediction.models import catalog
from gnm.prediction.predictors import gmr, landmarks
from gnm.prediction.predictors.core import camera
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_numpy
from PIL import Image

from fit_head import fit, observe
from head import FOCAL, HEAD

ref, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True)
PRIOR = {"front": 0.01, "front_side": 0.01}
kw = dict(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD)


def save(name, z, **info):
    (out / name).mkdir()
    np.save(out / name / "shape.npy", z)
    (out / name / "result.json").write_text(json.dumps(info, indent=1))
    print(name, {k: v for k, v in info.items() if k != "rows"}, flush=True)


save("standard", np.zeros(len(HEAD)), used=[])
im = np.asarray(Image.open(ref / "hair/front.png").convert("RGB"))
lm = landmarks.LandmarkModel.from_remote(**kw, preset=catalog.LandmarkModelPreset.VIT_LARGE)
box = iterative_detector.IterativeDetector(model=lm).predict_from_image(im)[0]
del lm
net = gmr.GMRModel.from_remote(**kw, preset=catalog.GMRModelPreset.VIT_LARGE, signature="inference_with_camera_to_image")
roi = net.roi_from_box(box)
K = np.array([[[FOCAL, 0, 512], [0, FOCAL, 512], [0, 0, 1]]], np.float32)
t = time.time()
p = net.predict_from_rois([im], [roi], camera_to_image=camera.PinholeIntrinsics(camera_to_image=K).crop([roi]))
auto = np.asarray(p.identity[0], float)[HEAD]
save("auto-front", auto, used=["front"], seconds=round(time.time() - t, 2), expression_norm=round(float(np.linalg.norm(p.expression[0])), 2), over_2sd=int((abs(auto) > 2).sum()))
np.savez(out / "auto-front/raw.npz", **{k: np.asarray(getattr(p, k)) for k in ("identity", "expression", "rotations", "translation")})
del net
for key in ("front", "front_side"):
    obs, cam = observe(ref, key.split("_"))
    print(key, "使う点", {k: int(o["ok"].sum()) for k, o in obs.items()}, "輪郭", {k: len(o["edge"]) for k, o in obs.items()})
    for name, c in (("standard", None), ("auto", auto)):
        h = fit(obs, cam, PRIOR[key], center=c)
        save(f"fix-{key}-from-{name}", h["z"], used=key.split("_"), start=name, prior=PRIOR[key], stop=h["stop"], rounds=len(h["rows"]) - 1, seconds=h["rows"][-1]["seconds"], over_2sd=int((abs(h["z"]) > 2).sum()), first=h["rows"][0], last=h["rows"][-1], rows=h["rows"])
