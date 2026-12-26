"""GNM Head の数値から頭を作り、reference.py と同じカメラに写す。座標は x 右、y 奥、z 上(m)。"""

import numpy as np
from gnm.prediction import gnm_loader
from gnm.shape import gnm_numpy
from scipy.spatial.transform import Rotation

g = gnm_loader.load_gnm_from_remote(gnm_numpy.GNM, version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD)
NAMES = list(g.identity_names)
HEAD = [i for i, n in enumerate(NAMES) if n.startswith("head_")]
axes = lambda v: v[..., [0, 2, 1]] * np.array([1.0, -1.0, 1.0])
BASIS = axes(np.asarray(g.vertex_identity_basis, float)[HEAD])  # (170, V, 3)
MEAN = axes(np.asarray(g.template_vertex_positions, float))
SKIN = g.vertex_group_mask("skin_exterior")
QUADS = np.asarray(g.quads)
SKIN_TRI = np.concatenate([QUADS[:, [0, 1, 2]], QUADS[:, [0, 2, 3]]])[np.tile(SKIN[QUADS].all(1), 2)]
# 額からあごまでの顔の前側
FACE = SKIN & (MEAN[:, 1] < -0.045) & (MEAN[:, 2] > 0.195) & (MEAN[:, 2] < 0.335)
FOCAL, SIZE = 85 / 36 * 1024, 1024


def shape(z):
    return MEAN + np.tensordot(z, BASIS, 1)


def place(v, pose):
    """pose = [回転3, 移動3, 大きさの対数]"""
    return np.exp(pose[6]) * v @ Rotation.from_rotvec(pose[:3]).as_matrix().T + pose[3:6]


def project(x, cam, view, grad=False):
    a = np.deg2rad(cam["angles"][view])
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    r = x @ R.T - (R @ np.array(cam["center"]) + [0, -cam["distance"], 0])
    uv = np.stack([SIZE / 2 + FOCAL * r[..., 0] / r[..., 1], SIZE / 2 - FOCAL * r[..., 2] / r[..., 1]], -1)
    if not grad:
        return uv
    d, o = r[..., 1], np.zeros_like(r[..., 1])
    J = FOCAL * np.stack([np.stack([1 / d, -r[..., 0] / d**2, o], -1), np.stack([o, r[..., 2] / d**2, -1 / d], -1)], -2)
    return uv, J @ R


def dense(v, tri, gap=0.001, facing=False):
    """面の上に点を置く。facing なら、その点の面の向きも返す。"""
    c = v[tri]
    n = np.ceil(np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / gap).astype(int).clip(1)
    out, up = [], []
    q = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-15)
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        m = i + j < k
        a, b = (i[m] + 1 / 3) / k, (j[m] + 1 / 3) / k
        out.append(np.einsum("kp,fpd->fkd", np.stack([1 - a - b, a, b], 1), c[n == k]).reshape(-1, 3))
        up.append(np.repeat(q[n == k], m.sum(), 0))
    return (np.concatenate(out), np.concatenate(up)) if facing else np.concatenate(out)


def normals(v, tri=SKIN_TRI):
    c = v[tri]
    n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    o = np.zeros_like(v)
    for i in range(3):
        np.add.at(o, tri[:, i], n)
    return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)
