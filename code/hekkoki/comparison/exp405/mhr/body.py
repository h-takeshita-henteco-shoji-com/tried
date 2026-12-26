"""MHR(InstantHMR が使う人体)版の body.py。fit.py から同じ名前で読み込む。

BASE は開始点の204個と45個の数値。43項目は、BASE に左右対称に足す差で表す。角度はラジアン。
"""

import os

import numpy as np
import onnxruntime as ort
from scipy import sparse

W, H, PX = 540, 800, 800 / 1.10
ANGLE = {"front": 0, "side": 90, "back": 180, "oblique": 45, "reverse": -45}
_s = ort.SessionOptions()
_s.intra_op_num_threads = 4
_net = ort.InferenceSession(os.environ["N"] + "/mhr-body.onnx", _s, providers=["CPUExecutionProvider"])
_pred = np.load(os.environ["PRED"])
F = _pred["faces"].astype(int)
ESTIMATE = (_pred["mhr_params"].astype(float), _pred["shape_params"].astype(float))
STANDARD = (np.zeros(204), np.zeros(45))
BASE = list(STANDARD)

# 項目: (動かす番号, 1単位, 動かしてよい幅)
POSE = {
    "arm_a": ([34, 44], 0.09, 1.2), "arm_b": ([35, 45], 0.09, 1.2), "arm_twist": ([33, 43], 0.09, 1.2),
    "elbow_bend": ([36, 46], 0.09, 1.5), "leg_a": ([51, 60], 0.05, 0.5), "leg_b": ([52, 61], 0.05, 0.5),
    "knee_bend": ([53, 62], 0.05, 0.7), "foot_bend": ([55, 64], 0.05, 0.5), "spine_bend": ([11, 17], 0.05, 0.4),
    "neck_bend": ([26], 0.05, 0.5), "head_bend": ([29], 0.05, 0.5),
}
SCALE = {
    "spine_length": [139], "neck_length": [140], "shoulder_width": [141], "uparms": [142], "lowarms": [143],
    "hands": [144, 145], "hip_width": [146], "hip_height": [147], "hip_depth": [148], "uplegs": [149],
    "lowlegs": [150], "foot_length": [153],
}
INDEX = {**{k: v[0] for k, v in POSE.items()}, **{"scale_" + k: v for k, v in SCALE.items()}}
FULL = {
    **{k: (0, u, -m, m) for k, (_, u, m) in POSE.items()},
    **{"scale_" + k: (0, 0.1, -0.6, 0.6) for k in SCALE},
    **{f"shape_{i:02d}": (0, 1, -3, 3) for i in range(20)},
}
SETS = {"full": FULL}


def vertices(p):
    m, s = BASE[0].copy(), BASE[1].copy()
    for k, x in p.items():
        if k.startswith("shape_"):
            s[int(k[6:])] += x
        else:
            m[INDEX[k]] += x
    v = _net.run(["vertices"], {"mhr_params": m[None].astype("f"), "shape_params": s[None].astype("f")})[0][0]
    # カメラの軸(x右、y下、z奥)から、x右、y奥、z上へ
    v = v[:, [0, 2, 1]].astype(float) * [1, 1, -1]
    v[:, 2] -= v[:, 2].min()
    return v / v[:, 2].max()


def sampler(v, gap=0.75 / PX):
    c = v[F]
    n = np.ceil(1.35 * np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / gap).astype(int).clip(1)
    row, col, val, at = [], [], [], 0
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        o = i + j < k
        a, b = (i[o] + 1 / 3) / k, (j[o] + 1 / 3) / k
        w = np.stack([1 - a - b, a, b], 1)
        f = F[n == k]
        m = len(f) * len(w)
        row.append(np.repeat(np.arange(at, at + m), 3))
        col.append(np.repeat(f, len(w), 0).ravel())
        val.append(np.tile(w, (len(f), 1)).ravel())
        at += m
    return sparse.csr_matrix((np.concatenate(val), (np.concatenate(row), np.concatenate(col))), shape=(at, len(v)))


def silhouette(v, S, view):
    c = (v.min(0) + v.max(0)) / 2
    t = np.deg2rad(ANGLE[view])
    d = S @ (v - c)
    x = (np.cos(t) * d[:, 0] - np.sin(t) * d[:, 1]) * PX + W / 2
    y = -d[:, 2] * PX + H / 2
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    m = np.zeros((H, W), bool)
    m[y[ok].astype(int), x[ok].astype(int)] = True
    return m


def iou(a, b):
    return float(100 * (a & b).sum() / (a | b).sum())
