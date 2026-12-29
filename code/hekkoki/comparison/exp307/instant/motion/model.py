import os, json, ctypes, subprocess
from pathlib import Path
import numpy as np
import onnxruntime as ort
from scipy.spatial.transform import Rotation as Rot
import trimesh
from scipy.optimize import least_squares

Q, T, B, O, A = [Path(os.environ[k]) for k in ["Q", "T", "B", "O", "A"]]
d = np.load(O / "role/03/E/prediction.npz")
faces = d["faces"].astype("i")
rig = np.load(Q.parent / "assets/rig.npz")
lod = np.load(Q.parent / "assets/lod1.npz")
names = rig["parameter_names"]
bones = rig["joint_names"]
owner = lod["skin_indices"][np.arange(18439), lod["skin_weights"].argmax(1)]
opts = ort.SessionOptions()
opts.intra_op_num_threads = 1
session = ort.InferenceSession(
    str(Q / "mhr-body.onnx"), opts, providers=["CPUExecutionProvider"]
)
identity = d["shape_params"]
orig = d["mhr_params"]
rest = orig.copy()
rest[:130] = 0


def predict(p=rest, a=identity):
    return session.run(
        None, dict(mhr_params=p.astype("f")[None], shape_params=a.astype("f")[None])
    )


axes = np.array([1, -1, -1])


def pose(p=rest, a=identity):
    j, v = predict(p, a)
    return j[0] * axes * scale + offset, v[0] * axes * scale + offset


scale = 1000
offset = np.zeros(3)
rest[[34, 44]] = -0.46
rest[[35, 45]] = -0.46
rest[[51, 60]] = 0.112
rest[[52, 61]] = -0.075
rest[68:122] = orig[68:122] * 0.32
scale *= 1500 / np.ptp(pose()[1][:, 1])
offset[1] = -pose()[1][:, 1].min()
j0, v0 = pose()
x, y, z = v0.T
hands = [(owner >= i) & (owner < i + 23) for i in [42, 78]]
feet = [(owner >= i) & (owner <= i + 4) for i in [20, 4]]


def unit(v):
    return v / np.linalg.norm(v)


def points(p):
    return (
        session.run(
            ["joints_3d"],
            dict(mhr_params=p.astype("f")[None], shape_params=identity[None]),
        )[0][0]
        * axes
        * scale
        + offset
    )


def fingers(p, i, angles, thumb=0.3):
    b = 68 + 27 * i
    p[b : b + 7] = np.array([0.22, -0.55, 0.20, -0.45, 0.24, 0.48, 0.55]) * thumb
    p[b + 11 : b + 23] = np.tile(angles, 4)


def box(p, size):
    return trimesh.creation.box(extents=size).apply_translation(p)


floor = [(box([0, -9, 0], [1050, 16, 1420]), [155, 188, 190])]

import sys

sys.path.append(str(Q.parent / "human/lib/python3.12/site-packages"))
import torch, mhr

torch.set_num_threads(2)
full = mhr.MHR.from_files(Q.parent / "assets", device="cpu", lod=1)


@torch.no_grad()
def expression(p, e):
    v = full(
        *[torch.from_numpy(np.asarray(a, "f")[None]) for a in (identity, p, e)],
        apply_correctives=False,
    )[0][0].numpy()
    return v * (scale * 0.01) + offset


ex0 = np.zeros(72)
parity = max(
    abs(expression(rest, ex0) - v0).max(),
    abs(expression(orig, ex0) - pose(orig)[1]).max(),
)
assert parity < 0.01


def expr(**kwargs):
    return np.array(
        [kwargs.get(n.split("_")[0], 0.0) for n in mhr.FACE_EXPRESSION_NAMES]
    )


emotions = dict(
    smile=expr(lipCornerPuller=1, cheekRaiser=0.68, jawDrop=0.16),
    anger=expr(browLowerer=1, lidTightener=0.68, lipPressor=0.65, noseWrinkler=0.35),
    sad=expr(innerBrowRaiser=0.94, lipCornerDepressor=1, chinRaiser=0.32),
    surprise=expr(
        jawDrop=0.85,
        upperLidRaiser=0.92,
        innerBrowRaiser=0.82,
        outerBrowRaiser=0.88,
        lowerLipDepressor=0.55,
        upperLipRaiser=0.55,
    ),
    blink=expr(eyesClosed=1),
)


def region_width(v, marks):
    return v[marks[1], 0] - v[marks[0], 0]


def widest(h, half, front):
    sel = np.where(
        (abs(y - h) < half) & (abs(x) < (170 if h < 1200 else 75)) & (z > front)
    )[0]
    return sel[np.argmin(x[sel])], sel[np.argmax(x[sel])]


waist = widest(878, 6, -90)
cheeks = widest(1378, 6, 63)


def shape_shift(marks, ratio):
    r, l = marks
    axis = lod["shape_vectors"][:45, l, 0] - lod["shape_vectors"][:45, r, 0]
    shift = axis / np.linalg.norm(axis)
    for i in range(2):
        shift *= (
            ratio
            * region_width(v0, marks)
            / (
                region_width(pose(a=identity + shift)[1], marks)
                - region_width(v0, marks)
            )
        )
    return shift


def length(j, k):
    a, b, c = [5, 7, 62] if k == "arm" else [9, 11, 13]
    return np.linalg.norm(j[a] - j[b]) + np.linalg.norm(j[b] - j[c])


def extend(k, idx):
    shift = np.zeros(204)
    shift[idx] = 0.1
    for i in range(4):
        shift *= 0.08 / (length(points(rest + shift), k) / length(j0, k) - 1)
    return shift


shapes = dict(
    build=shape_shift(waist, 0.10),
    face=shape_shift(cheeks, 0.08),
    arm=extend("arm", [142, 143]),
    leg=extend("leg", [149, 150]),
    height=0,
)


def dimensions(j, v):
    return np.array(
        [
            np.ptp(v[:, 1]),
            region_width(v, waist),
            region_width(v, cheeks),
            length(j, "arm"),
            length(j, "leg"),
        ]
    )
