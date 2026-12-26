"""python yome.py 見本のフォルダ 出力先 : #403 の嫁の顔に合わせる。"""

import json
import sys
from pathlib import Path

import numpy as np

from fit_photo import fit, observe

ref, out = Path(sys.argv[1]), Path(sys.argv[2])
for key in ("front", "front_side"):
    views = key.split("_")
    h = fit(observe(ref, views), 2070)
    d = out / f"yome-{key}"
    d.mkdir(parents=True)
    np.save(d / "shape.npy", h["z"])
    np.save(d / "expression.npy", h["e"])
    info = {"used": views, "rounds": h["rounds"], "seconds": h["seconds"], "first": h["first"], "last": h["last"], "over_2sd": int((abs(h["z"]) > 2).sum()), "pose": {k: v.tolist() for k, v in h["pose"].items()}}
    (d / "result.json").write_text(json.dumps(info, indent=1))
    print(key, {k: v for k, v in info.items() if k != "pose"}, "向き(度)", {k: np.rad2deg(np.linalg.norm(v[:3])).round(1) for k, v in h["pose"].items()})
