"""GNM Body の数値から頂点を作り、輪郭を描く。描き方は views.py と同じ(平行投影、外形の中心を原点、全高を1)。"""

import os

import numpy as np
from gnm.shape import gnm_numpy
from scipy import ndimage, sparse

g = gnm_numpy.GNM.from_custom_file(os.environ["G"] + "/gnm_body.npz")
W, H, PX = 540, 800, 800 / 1.10
ANGLE = {"front": 0, "side": 90, "back": 180, "oblique": 45, "reverse": -45}
NAMES = list(g.identity_names)
JOINTS = list(g.joint_names)

# 名前に out が付く3項目は、増やすと腕や脚が閉じる。
# 名前: (初期値, 1単位の大きさ, 下限, 上限)。角度は度、skel と body は人体ツール固有の係数。
# THREE は前回の T-K と同じ3項目。前回「肩の係数」と書いた値は skel_arm に当たる。
THREE = {
    "arm_out": (12, 5, -20, 60),
    "leg_out": (0, 3, -10, 20),
    "skel_arm": (0, 0.05, -0.4, 0.4),
}
POSE = {
    "arm_out": (12, 5, -20, 60),
    "arm_fwd": (0, 5, -40, 60),
    "elbow_fwd": (0, 5, -10, 90),
    "elbow_out": (0, 5, -30, 30),
    "leg_out": (0, 3, -10, 20),
    "leg_fwd": (0, 3, -20, 30),
    "knee_back": (0, 3, -5, 40),
    "foot_up": (0, 3, -25, 25),
    "spine_fwd": (0, 3, -20, 20),
    "neck_fwd": (0, 3, -25, 25),
    "head_fwd": (0, 3, -25, 25),
}
SKEL = [
    "shoulder", "arm", "elbow", "hand", "spine_1", "spine_2", "spine_3",
    "neck", "head", "leg", "knee", "foot",
]
# 骨の長さの1単位は、人体ツールが示す個人差の標準偏差にする。
_sd = np.linalg.norm(g.skeletal_pca_mapping, axis=0)
SKEL_SD = [
    float(_sd[NAMES.index(k if k in NAMES else "skel_right_" + k[5:])])
    for k in ["skel_" + n for n in SKEL]
]
FULL = {
    **POSE,
    **{"skel_" + n: (0, s, -3 * s, 3 * s) for n, s in zip(SKEL, SKEL_SD)},
    **{f"body_{i:03d}": (0, 1, -3, 3) for i in range(20)},
}
SETS = {"3": THREE, "full": FULL}


def vertices(p):
    r = np.zeros((g.num_joints, 3), np.float32)
    a = np.zeros(g.identity_dim, np.float32)
    get = lambda k: p.get(k, 0.0)
    for name, s in [("right", -1), ("left", 1)]:
        r[JOINTS.index(name + "_arm")] = [-get("arm_fwd"), 0, -s * get("arm_out")]
        r[JOINTS.index(name + "_elbow")] = [-get("elbow_fwd"), 0, -s * get("elbow_out")]
        r[JOINTS.index(name + "_leg")] = [-get("leg_fwd"), 0, -s * get("leg_out")]
        r[JOINTS.index(name + "_knee")] = [get("knee_back"), 0, 0]
        r[JOINTS.index(name + "_foot")] = [-get("foot_up"), 0, 0]
    r[JOINTS.index("spine_1")] = [get("spine_fwd"), 0, 0]
    r[JOINTS.index("neck")] = [get("neck_fwd"), 0, 0]
    r[JOINTS.index("head")] = [get("head_fwd"), 0, 0]
    for k, x in p.items():
        if k.startswith("body_"):
            a[NAMES.index(k)] = x
        elif k.startswith("skel_"):
            for n in [k, "skel_right_" + k[5:], "skel_left_" + k[5:]]:
                if n in NAMES:
                    a[NAMES.index(n)] = x
    v = g(
        identity=a, rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r))
    )
    v = np.asarray(v[:, [0, 2, 1]] * [1, -1, 1], dtype=float)
    v[:, 2] -= v[:, 2].min()
    return v / v[:, 2].max()


def sampler(v, gap=0.75 / PX):
    """面の上に1画素より細かい間隔で点を置く。形を変えても使い回す。"""
    q = np.asarray(g.quads)
    c = v[q]
    n = np.ceil(1.35 * np.maximum(
        np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / gap, 1)).astype(int)
    row, col, val = [], [], []
    at = 0
    for k in np.unique(n):
        t = (np.arange(k) + 0.5) / k
        s, u = [x.ravel() for x in np.meshgrid(t, t)]
        w = np.stack([(1 - s) * (1 - u), s * (1 - u), s * u, (1 - s) * u], 1)
        f = q[n == k]
        m = len(f) * len(w)
        row.append(np.repeat(np.arange(at, at + m), 4))
        col.append(np.repeat(f, len(w), 0).ravel())
        val.append(np.tile(w, (len(f), 1)).ravel())
        at += m
    return sparse.csr_matrix(
        (np.concatenate(val), (np.concatenate(row), np.concatenate(col))),
        shape=(at, len(v)),
    )


def silhouette(v, S, view, step=1):
    c = (v.min(0) + v.max(0)) / 2
    t = np.deg2rad(ANGLE[view] if isinstance(view, str) else view)
    d = S @ (v - c)
    x = (np.cos(t) * d[:, 0] - np.sin(t) * d[:, 1]) * PX + W / 2
    y = -d[:, 2] * PX + H / 2
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    m = np.zeros((H // step, W // step), bool)
    m[(y[ok] / step).astype(int), (x[ok] / step).astype(int)] = True
    return m


def iou(a, b):
    return float(100 * (a & b).sum() / (a | b).sum())
