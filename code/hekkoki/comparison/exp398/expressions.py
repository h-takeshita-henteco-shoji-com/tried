"""Prepare independent eyelid and mouth offsets for the two MHR bodies."""

import sys
from pathlib import Path

import numpy as np
import torch
from mhr import FACE_EXPRESSION_NAMES, MHR

assets, cache = map(Path, sys.argv[1:])
torch.set_num_threads(3)
model = MHR.from_files(cache / "assets", device="cpu", lod=1)
for code, file, keys in [
    ("B2", cache / "exp306/mhr.npz", ("identity_coeffs", "model_parameters")),
    (
        "E",
        assets / "307/instant/role/03/E/prediction.npz",
        ("shape_params", "mhr_params"),
    ),
]:
    data = np.load(file)
    identity, pose = [torch.from_numpy(data[k].reshape(1, -1)) for k in keys]
    for state in ["base", "blink", "mouth"]:
        face = torch.zeros(1, 72)
        if state == "blink":
            face[0, 12:14] = 1
        if state == "mouth":
            face[0, 24] = 0.65
            face[0, 54:56] = 0.75
            face[0, 70:72] = 0.55
        v = (
            model(identity, pose, face, apply_correctives=code == "B2")[0][0]
            .detach()
            .numpy()
        )
        if state == "base":
            base = v
        else:
            offset = (v - base)[:, [0, 2, 1]] * [1, -1, 1]
            np.save(
                cache / "nov-check/398" / (code + state + ".npy"),
                offset * 1.5 / np.ptp(base[:, 1]),
            )
print([(i, FACE_EXPRESSION_NAMES[i]) for i in (12, 13, 24, 54, 55, 70, 71)])
