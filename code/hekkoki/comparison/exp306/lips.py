"""Additional B2 lip test, keeping the initial pose and result intact."""

import os
from pathlib import Path
import numpy as np
import torch
from mhr import MHR, FACE_EXPRESSION_NAMES

cache = Path(os.environ["CACHE"])
root = cache / "exp306"
torch.set_num_threads(4)
m = MHR.from_files(cache / "assets", device="cpu", lod=1)
data = np.load(root / "mhr.npz")
identity, pose, face = [
    torch.from_numpy(data[k])
    for k in ["identity_coeffs", "model_parameters", "face_expr_coeffs"]
]
for i, k in enumerate(FACE_EXPRESSION_NAMES):
    if k.startswith("lowerLipDepressor"):
        face[0, i] = 0.75
    if k.startswith("upperLipRaiser"):
        face[0, i] = 0.55
    if k == "jawDrop":
        face[0, i] = 0.65
v = m(identity, pose, face)[0][0].detach().numpy()
np.save(
    root / "lips.npy",
    (v - data["v"])[:, [0, 2, 1]] * [1, -1, 1] * 1.5 / np.ptp(data["v"][:, 1]),
)
