"""Compare opaque silhouettes at fixed camera, with no alignment per view."""

import csv, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(sys.argv[1])
views = ["front", "side", "back", "oblique", "reverse"]


def masks(path):
    return [np.asarray(Image.open(path / (v + ".png")))[:, :, 3] >= 128 for v in views]


def extent(path):
    return np.array(json.loads((path / "extent.json").read_text()))[:2]


with (root / "scores.csv").open("w") as file:
    w = csv.writer(file)
    w.writerow(
        ["subject", "input", "method", *views, "width_error_pct", "depth_error_pct"]
    )
    for name in ["scan", "role"]:
        ref = (Path(sys.argv[2]) if len(sys.argv) > 2 else root) / name / "reference"
        target = masks(ref)
        for trial in sorted((root / name).glob("0?/?")):
            result = masks(trial)
            for mask in result + target:
                assert (
                    mask.any()
                    and not mask[[0, -1]].any()
                    and not mask[:, [0, -1]].any()
                )
            scores = [
                100 * (a & b).sum() / (a | b).sum() for a, b in zip(result, target)
            ]
            errors = 100 * (extent(trial) / extent(ref) - 1)
            w.writerow(
                [
                    name,
                    trial.parent.name,
                    trial.name,
                    *[round(x, 1) for x in [*scores, *errors]],
                ]
            )
