"""Only the front silhouette is used for parameter search. No depth or test views."""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

path = Path(sys.argv[1])
out = Path(sys.argv[2])
sha = hashlib.sha256(path.read_bytes()).hexdigest()
if sys.argv[3] == "measure":
    from PIL import Image

    mask = np.asarray(Image.open(path))[:, :, 3] >= 128
    y, x = np.where(mask)
    # half-width profile centred on the silhouette, from floor upwards
    z = (y.max() - y) / (y.max() - y.min())
    bins = np.linspace(0.04, 0.94, 61)
    half = np.abs(x - (x.min() + x.max()) / 2) / (y.max() - y.min())
    profile = [float(half[np.abs(z - i) < 0.008].max()) for i in bins]
    (out / "measure.json").write_text(
        json.dumps(
            {
                "sha": sha,
                "height": int(np.ptp(y)),
                "span": int(np.ptp(x)),
                "bins": bins.tolist(),
                "profile": profile,
            },
            indent=2,
        )
    )
    sys.exit()

from gnm.shape import gnm_numpy

g = gnm_numpy.GNM.from_custom_file(os.environ["G"] + "/gnm_body.npz")
meas = json.loads((out / "measure.json").read_text())
assert sha == meas["sha"]


def body(p):
    arm, leg, shoulder = p
    r = np.zeros((g.num_joints, 3), np.float32)
    a = np.zeros(g.identity_dim, np.float32)
    for side, i, j in [(-1, 9, 56), (1, 33, 60)]:
        a[g.identity_names.index("skel_" + g.joint_names[i])] = shoulder
        r[i, 2] = -side * arm
        r[j, 2] = -side * leg
    v = g(
        identity=a, rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r))
    )
    v = v[:, [0, 2, 1]] * [1, -1, 1]
    v[:, 2] -= v[:, 2].min()
    return v / v[:, 2].max()


def loss(p):
    v = body(p)
    x = np.abs(v[:, 0] - (v[:, 0].min() + v[:, 0].max()) * 0.5)
    w = [x[np.abs(v[:, 2] - i) < 0.008].max(initial=0) for i in meas["bins"]]
    return float(np.mean(np.abs(np.array(w) - meas["profile"])))


def save(key, p):
    folder = out / key
    folder.mkdir()
    v = body(p)
    np.savez_compressed(folder / "raw.npz", v=v, f=g.quads)
    (folder / "parameters.json").write_text(
        json.dumps(
            {
                "source": sha if key != "F" else None,
                "arm_deg": p[0],
                "leg_deg": p[1],
                "shoulder": p[2],
            },
            indent=2,
        )
    )


save("F", [12, 0, 0])
# Codex estimate based on fingertip span ~60% of height and ankle spacing ~21%.
p = [10, 4, 0]
save("I", p)
trials = []
for steps in [[4, 3, 0.04], [1, 1, 0.01]]:
    for i, step in enumerate(steps):
        choices = []
        for j in [-2, -1, 0, 1, 2]:
            q = p.copy()
            q[i] += step * j
            err = loss(q)
            trials.append([*q, err])
            choices.append((err, q))
        p = min(choices)[1]
save("K", p)
(out / "search.json").write_text(json.dumps(trials))
