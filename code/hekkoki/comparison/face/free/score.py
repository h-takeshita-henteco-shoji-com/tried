"""正解の立体との比べ方と、面の崩れの数え方。"""

import json
import os
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import fit_any as A
import free as F
from fit_head import distance
from head import FACE, FOCAL

CACHE = Path(os.environ["CACHE"])
PRIOR = {"gnm": 0.01, "mh": 0.01}  # 第5段階で選んだ値


def practice(k):
    p = CACHE / "face/practice" / str(k)
    obs = A.observe(p, ["front", "side"], 5)
    for x in obs.values():  # 見本では髪で見えない、額より上の輪郭は使わない
        x["edge"] = x["edge"][x["edge"][:, 1] > 400]
    d = np.load(p / "body.npz")
    f = d["f"]
    tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    n = F.vertex_normals(d["v"], tri[(d["color"] != 1)[np.r_[np.arange(len(f)), np.arange(len(f))]]])[0]
    return p, obs, d["v"][FACE], n[FACE]


def numbers(M, obs, focal=FOCAL, skull=0.0):
    p = PRIOR[M.m.name]
    return A.fit(M.m, obs, focal, prior=p, prior_face=3 * p, skull=skull)


def surface(M, v, points, normals=None):
    """正解の点から表面までの距離(mm)と、面の傾きの差(度)。"""
    m = M.m
    face = (m.mean[:, 1] < -0.045) & (m.mean[:, 2] > 0.195) & (m.mean[:, 2] < 0.335)
    e = distance(points, v, tri=m.tri, face=face).mean()
    if normals is None:
        return e, None
    # 向きと位置だけを合わせ、いちばん近い点どうしの面の向きを比べる
    used = np.unique(M.tri)
    vn = F.vertex_normals(v[: M.n], M.tri)[0]
    c = v[: M.n][M.tri]
    w = np.array([(a, b, 1 - a - b) for a in (0.1, 0.45, 0.8) for b in (0.1, 0.45, 0.8) if a + b < 1])
    s = np.einsum("kp,fpd->fkd", w, c).reshape(-1, 3)
    sn = np.einsum("kp,fpd->fkd", w, vn[M.tri]).reshape(-1, 3)
    p, q = points - points.mean(0), normals
    s = s - v[face].mean(0)
    tree = cKDTree(s)
    for _ in range(30):
        d, k = tree.query(p)
        g = d < max(0.004, np.quantile(d, 0.95))
        a, b = p[g].mean(0), s[k[g]].mean(0)
        U, _, Vt = np.linalg.svd((p[g] - a).T @ (s[k[g]] - b))
        R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
        size = ((s[k[g]] - b) * ((p[g] - a) @ R.T)).sum() / ((p[g] - a) ** 2).sum()
        p, q = (p - a) @ R.T * size + b, q @ R.T
    d, k = tree.query(p)
    dot = (sn[k] / np.linalg.norm(sn[k], axis=1, keepdims=True).clip(1e-9) * q).sum(1)
    return e, float(np.rad2deg(np.arccos(dot[dot > 0].clip(-1, 1))).mean())


def faces(M):
    """まばたきと、口を開けた表情の動き。"""
    n = M.n
    if M.m.name == "gnm":
        lid = np.load(CACHE / "nov-check/398/blink-face.npy").ravel()
        open_ = np.load(CACHE / "gnm-smoke/samples.npz")["expression"].ravel()
        return {"face": 0, "blink": np.tensordot(lid, M.m.expr, 1), "mouth": np.tensordot(open_, M.m.expr, 1)}
    names = list(np.load(CACHE / "face/mh.npz")["names"])
    e = lambda **k: sum(M.m.expr[names.index(a.replace("_", "-"))] * v / 0.5 for a, v in k.items())
    return {"face": 0, "blink": e(eye_left_closure=0.8, eye_right_closure=0.8), "mouth": e(mouth_open=0.45)}


def broken(M, before, after, states):
    """数値だけで合わせた頭と比べて、裏返った面の割合(%)。顔の前側だけを数える。"""
    t = M.tri[M.front[M.tri].all(1)]
    out = {}
    for name, d in states.items():
        a, b = [(x + d)[: M.n][t] for x in (before, after)]
        na, nb = [np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]) for c in (a, b)]
        out[name] = round(100 * float(((na * nb).sum(1) < 0).mean()), 3)
    return out
