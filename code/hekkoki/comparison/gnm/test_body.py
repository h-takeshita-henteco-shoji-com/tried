"""Numbers in mm. Only the baseline is normalized to 1500 mm."""

from pathlib import Path
import hashlib, json, os
import numpy as np
from gnm.shape import gnm_numpy

cache = Path(os.environ["G"])
out = Path(os.environ["O"])
path = cache / "gnm_body.npz"
assert (
    hashlib.sha256(path.read_bytes()).hexdigest()
    == "262c7a3ff1a3b28926b3b251324a58c465eace7a8d1950c9da28f41db3556353"
)
g = gnm_numpy.GNM.from_custom_file(str(path))
skel = [g.identity_names.index("skel_" + side + "_arm") for side in ["right", "left"]]
expr = np.zeros(g.expression_dim, np.float32)
zero = np.zeros(g.identity_dim, np.float32)
rest = np.zeros((g.num_joints, 3), np.float32)
rest[[9, 33], 2] = np.deg2rad([12, -12])
scale = 1500 / np.ptp(
    g(rotations=g.world_aligned_to_bone_aligned_rotations(rest))[:, 1]
)
ground = float(g(rotations=g.world_aligned_to_bone_aligned_rotations(rest))[:, 1].min())


def pose(delta, angle=0, face=None, adjust=(0, 0, 0)):
    a = zero.copy()
    a[skel] = delta
    r = rest.copy()
    r[33, :2] = np.deg2rad(adjust[:2])
    r[35, 0] = np.deg2rad(adjust[2])
    r[34] = np.deg2rad(angle) * np.array([-0.72, -0.694, 0]) / np.hypot(0.72, 0.694)
    v = g(
        identity=a,
        expression=expr if face is None else face,
        rotations=g.world_aligned_to_bone_aligned_rotations(r),
    )
    v = (v[:, [0, 2, 1]] - [0, 0, ground]) * [scale, -scale, scale]
    assert np.isfinite(v).all()
    return v


v = pose(0)


def pair(target, group="skin_exterior"):
    return [
        int(
            np.argmin(
                np.where(
                    g.vertex_group_mask(group),
                    np.linalg.norm(v - np.array(target) * [s, 1, 1], axis=1),
                    np.inf,
                )
            )
        )
        for s in [-1, 1]
    ]


marks = dict(
    shoulder=pair([170, 5, 1265]),
    eye=pair([27, -112, 1409], "pupils"),
    cheek=pair([68, -55, 1375]),
    wrist=pair([396, -32, 821]),
    tip=pair([470, -125, 700]),
)


def widths(p):
    m = {k: float(np.ptp(p[marks[k], 0])) for k in ["shoulder", "eye", "cheek"]}
    for i, side in enumerate(["right", "left"]):
        m[side + "_hand"] = float(
            np.linalg.norm(p[marks["tip"][i]] - p[marks["wrist"][i]])
        )
    m["height"] = float(np.ptp(p[:, 2]))
    return m


base = widths(v)
target = base["shoulder"] * 1.05
trial = widths(pose(0.05))
delta = 0.05 * (target - base["shoulder"]) / (trial["shoulder"] - base["shoulder"])
wide = pose(delta)
diff = np.linalg.norm(wide - v, axis=1)
# Ask for a small opening at the centre of the mouth. Penalize extreme coefficients.
b = g.expression_basis.astype(np.float32, copy=False)
features = []
targets = []
for key, dz in [("upper_lip", 1), ("lower_lip", -7)]:
    ids = np.flatnonzero(g.vertex_group_mask(key) & (np.abs(v[:, 0]) < 10))
    features.append(b[:, ids].mean(1)[:, 1] * scale)
    targets.append(dz)
A = np.stack(features)
talk = (A.T @ np.linalg.solve(A @ A.T + 0.01 * np.eye(2), targets)).astype("f")
assert np.max(abs(talk)) < 10
report = dict(
    before=base,
    raw_5pct=trial,
    after=widths(wide),
    target_mm=target,
    delta=float(delta),
    marks=marks,
    xyz_before={k: v[ids].tolist() for k, ids in marks.items()},
    head_above_1300_max_mm=float(diff[v[:, 2] > 1300].max()),
    reach={},
    lip_motion_mm={},
)
report["pass_mm"] = {
    k: bool(abs(val - (target if k == "shoulder" else base[k])) <= 1)
    for k, val in report["after"].items()
}
data = dict(faces=g.quads, expression=talk, rest=rest)
for key in [
    "skin",
    "eyes",
    "irises",
    "pupils",
    "upper_lip",
    "lower_lip",
    "teeth",
    "left_hand",
    "right_hand",
]:
    data[key] = g.vertex_group_mask(key)
for name, x in [("before", 0), ("after", delta)]:
    seq = np.stack([pose(x, a) for a in range(0, 49, 4)])
    data[name] = seq
    data[name + "_talk"] = pose(x, face=talk)
    p = seq[-1][data["left_hand"]]
    distance = np.hypot(np.hypot(p[:, 0] - 440, p[:, 1] + 470) - 65, p[:, 2] - 1080)
    report["reach"][name] = dict(
        rim_distance_mm=float(distance.min()), tip=seq[-1][marks["tip"][1]].tolist()
    )
    report["lip_motion_mm"][name] = [
        float((data[name + "_talk"] - seq[0])[data[k] & (abs(v[:, 0]) < 10), 2].mean())
        for k in ["upper_lip", "lower_lip"]
    ]
# Reuse a fixed point near the camera-facing arm on the bowl rim.
from scipy.optimize import least_squares

goal = np.array([440, -405, 1080])
tip = marks["tip"][1]
result = None
for key, x in [("before", 0), ("after", delta)]:

    def error(q):
        p = pose(x, q[2], adjust=q[[0, 1, 3]])
        hand = p[data["left_hand"]]
        depth = np.maximum(0, 65 - np.hypot(hand[:, 0] - 440, hand[:, 1] + 470))
        return np.r_[
            p[tip] - goal,
            np.minimum(depth, np.maximum(0, 1080 - hand[:, 2])),
            q[3] * 0.001,
        ]

    if result is not None:
        data["reuse"] = np.stack(
            [
                pose(x, t * result.x[2], adjust=t * result.x[[0, 1, 3]])
                for t in np.linspace(0, 1, 13)
            ]
        )
        report["reuse_mm"] = float(np.linalg.norm(error(result.x)[:3]))
    result = least_squares(
        error,
        [-35, 4, 39, -15],
        bounds=([-85, -85, 0, -58], [50, 50, 120, 58]),
        diff_step=0.0005,
        gtol=1e-4,
        max_nfev=40,
    )
    report["reach"][key].update(
        degrees=result.x.tolist(), corrected_mm=float(np.linalg.norm(result.fun[:3]))
    )
    data[key + "_aim"] = np.stack(
        [
            pose(x, t * result.x[2], adjust=t * result.x[[0, 1, 3]])
            for t in np.linspace(0, 1, 13)
        ]
    )
for name in ["before_aim", "after_aim", "reuse"]:
    p = data[name][:, data["left_hand"]]
    depth = 65 - np.hypot(p[:, :, 0] - 440, p[:, :, 1] + 470)
    report[name + "_encroachment_mm"] = float(
        np.maximum(0, np.minimum(depth, 1080 - p[:, :, 2])).max()
    )
report["tip_shift_mm"] = float(
    np.linalg.norm((data["after"][-1] - data["before"][-1])[marks["tip"][1]])
)
assert np.array_equal(pose(0), data["before"][0])
report["reset_identical"] = True
report["sides_mm"] = (wide[marks["shoulder"], 0] - v[marks["shoulder"], 0]).tolist()
(out / "metrics.json").write_text(json.dumps(report, indent=2))
np.savez(cache / "samples.npz", **data)
print({k: val for k, val in report.items() if k not in ("xyz_before", "marks")})
