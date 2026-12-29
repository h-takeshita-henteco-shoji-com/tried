"""fit_photo.py と同じ手順を、GNM・MHR・MakeHuman のどれにも使えるようにしたもの。"""

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage, sparse
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import head as gnm
from fit_head import CHIN, MARK, ON_SKIN
from fit_photo import TURN, observe  # noqa: F401  ほかのファイルからも使う

CACHE = Path(os.environ["CACHE"]) / "face"
PUPIL = np.abs(gnm.MEAN[gnm.g.vertex_group_mask("pupils")][:, 0]).mean()
PUPIL_Z = gnm.MEAN[gnm.g.vertex_group_mask("pupils")][:, 2].mean()
CHIN_MARK = int(np.argmin(np.linalg.norm(gnm.MEAN[MARK] - gnm.MEAN[CHIN], axis=1) + 9 * ~ON_SKIN))


@dataclass
class Model:
    name: str
    mean: np.ndarray  # 頭の点(m)。目の間隔をGNMにそろえる
    basis: np.ndarray  # 形の数値1単位の動き
    expr: np.ndarray
    lo: np.ndarray
    hi: np.ndarray
    elo: np.ndarray
    tri: np.ndarray
    mark: sparse.csr_matrix  # 729点を、頭の点の重み付き平均で表す
    ok: np.ndarray
    scale: float  # 元の大きさに戻す倍率
    shift: np.ndarray = None
    ids: np.ndarray = None  # 体の点の番号


def landmarks_on(folder, v, tri):
    """標準の顔の画像で読み取った特徴点を、面の上の位置に対応させる。"""
    cam = json.loads((folder / "camera.json").read_text())
    z = np.load(folder / "landmarks.npz")
    near = np.linalg.norm(v - cam["center"], axis=1) < 0.2
    t = tri[near[tri].all(1)]
    c = v[t]
    n = np.ceil(np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / 0.0006).astype(int).clip(1, 40)
    T, W = [], []
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        m = i + j < k
        a, b = (i[m] + 1 / 3) / k, (j[m] + 1 / 3) / k
        sel = np.flatnonzero(n == k)
        T.append(np.repeat(sel, m.sum()))
        W.append(np.tile(np.stack([1 - a - b, a, b], 1), (len(sel), 1)))
    T, W = np.concatenate(T), np.concatenate(W)
    p = np.einsum("ni,nid->nd", W, c[T])
    up = gnm.normals(gnm.MEAN)[MARK]
    best, rows = np.full(len(MARK), 0.25), [None] * len(MARK)
    for view, a in cam["angles"].items():
        r = np.deg2rad(a)
        R = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])
        q = p @ R.T - (R @ np.array(cam["center"]) + [0, -1, 0])
        uv = np.stack([512 + gnm.FOCAL * q[:, 0] / q[:, 1], 512 - gnm.FOCAL * q[:, 2] / q[:, 1]], 1)
        buf = np.full((1024, 1024), 9.0)
        ij = uv.round().astype(int).clip(0, 1023)
        np.minimum.at(buf, (ij[:, 1], ij[:, 0]), q[:, 1])
        seen = q[:, 1] < ndimage.minimum_filter(buf, 3)[ij[:, 1], ij[:, 0]] + 0.003
        idx = np.flatnonzero(seen)
        d, k = cKDTree(uv[idx]).query(z[view])
        face = -(up @ R.T)[:, 1]
        for i in np.flatnonzero(ON_SKIN & (face > best) & (d < 4)):
            best[i], rows[i] = face[i], idx[k[i]]
    M = sparse.lil_matrix((len(MARK), len(v)))
    ok = np.array([x is not None for x in rows])
    for i in np.flatnonzero(ok):
        for a, w in zip(t[T[rows[i]]], W[rows[i]]):
            M[i, a] += w
    return M.tocsr(), ok


def split(v, tri):
    """面を細かく分ける。新しい点は辺の中点なので、形の数値を変えても対応が崩れない。"""
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1)
    u, inv = np.unique(e, axis=0, return_inverse=True)
    n, m = len(v), len(tri)
    a, b, c = (inv.reshape(3, m) + n)
    S = sparse.vstack([sparse.identity(n), sparse.csr_matrix((np.full(2 * len(u), 0.5), (np.repeat(np.arange(len(u)), 2), u.ravel())), shape=(len(u), n))]).tocsr()
    t = np.concatenate([np.stack([tri[:, 0], a, c], 1), np.stack([a, tri[:, 1], b], 1), np.stack([c, b, tri[:, 2]], 1), np.stack([a, b, c], 1)])
    return S, t


def load(name):
    if name == "gnm":
        n = len(gnm.MEAN)
        M = sparse.csr_matrix((np.ones(len(MARK)), (np.arange(len(MARK)), MARK)), shape=(len(MARK), n))
        k, e = len(gnm.HEAD), gnm.axes(np.asarray(gnm.g.expression_basis, float))
        return Model(name, gnm.MEAN, gnm.BASIS, e, np.full(k, -3.0), np.full(k, 3.0), np.full(len(e), -np.inf), gnm.SKIN_TRI, M, ON_SKIN, 1.0)
    d = np.load(CACHE / (name + ".npz"))
    folder = CACHE / "neutral" / name
    v, tri = d["mean"], d["faces"].astype(int)
    M, ok = landmarks_on(folder, v, tri)
    c = np.array(json.loads((folder / "camera.json").read_text())["center"])
    keep = v[:, 2] > c[2] - 0.17
    tri = tri[keep[tri].all(1)]
    ids = np.unique(tri)
    back = np.full(len(v), -1)
    back[ids] = np.arange(len(ids))
    tri, M = back[tri], M[:, ids]
    v, basis, expr = v[ids], d["ident"][:, ids].astype(float), d["expr"][:, ids].astype(float)
    if name == "mh":
        S, tri = split(v, tri)
        v, basis, expr = S @ v, np.stack([S @ b for b in basis]), np.stack([S @ b for b in expr])
        M = sparse.hstack([M, sparse.csr_matrix((M.shape[0], len(v) - M.shape[1]))]).tocsr()
        basis, expr = basis * 0.5, expr * 0.5  # 値0〜1を、標準偏差0.5とみなして0〜2に直す
        lo, hi, elo = np.zeros(len(basis)), np.full(len(basis), 2.0), np.zeros(len(expr))
    else:
        lo, hi, elo = np.full(len(basis), -3.0), np.full(len(basis), 3.0), np.zeros(len(expr))
    p = M @ v
    eye = [np.abs(gnm.MEAN[MARK][:, 0] - s * PUPIL) < 0.02 for s in (-1, 1)]
    level = np.abs(gnm.MEAN[MARK][:, 2] - PUPIL_Z) < 0.011
    front = gnm.MEAN[MARK][:, 1] < -0.05
    mine = np.linalg.norm(p[eye[1] & level & front & ok].mean(0) - p[eye[0] & level & front & ok].mean(0))
    q = gnm.MEAN[MARK]
    theirs = np.linalg.norm(q[eye[1] & level & front & ok].mean(0) - q[eye[0] & level & front & ok].mean(0))
    k = theirs / mine
    shift = q[ok].mean(0) - p[ok].mean(0) * k  # 位置の初期値をGNMとそろえる
    return Model(name, v * k + shift, basis * k, expr * k, lo, hi, elo, tri, M, ok, k, shift, ids)


def fit(m, obs, focal=2070, prior=0.01, prior_face=0.03, skull=0.008, rounds=40, z0=None, move=True, log=None):
    ns, ne, nv = len(m.basis), len(m.expr), len(obs)
    z, e = np.zeros(ns) if z0 is None else z0.copy(), np.zeros(ne)
    top = np.flatnonzero(m.mean[:, 2] > PUPIL_Z + 0.027)
    top = top[:: max(1, len(top) // 900)]
    MB = np.stack([m.mark @ b for b in m.basis])
    ME = np.stack([m.mark @ b for b in m.expr])
    w3s = [(1 / 3, 1 / 3, 1 / 3), (0.7, 0.15, 0.15), (0.15, 0.7, 0.15), (0.15, 0.15, 0.7)]
    pose = {}
    for v, o in obs.items():
        r = Rotation.from_euler("z", TURN[v], degrees=True).as_rotvec()
        c = Rotation.from_rotvec(r).apply((m.mark @ m.mean)[m.ok].mean(0))
        a = o["uv"][o["ok"] & m.ok].mean(0)
        pose[v] = np.r_[r, (a[0] - o["size"][0] / 2) / focal - c[0], 1 - c[1], -(a[1] - o["size"][1] / 2) / focal - c[2]]

    def measure(z, e, pose, grad):
        local = m.mean + np.tensordot(z, m.basis, 1) + np.tensordot(e, m.expr, 1)
        n0 = gnm.normals(local, m.tri)
        lm, ln = m.mark @ local, m.mark @ n0
        R, J, stats = [], [], {}
        for vi, (view, o) in enumerate(obs.items()):
            rot, t = Rotation.from_rotvec(pose[view][:3]).as_matrix(), pose[view][3:]
            w, h = o["size"]
            see = lambda x: np.stack([w / 2 + focal * x[:, 0] / x[:, 1], h / 2 - focal * x[:, 2] / x[:, 1]], 1)

            def D(x):
                d, q = x[:, 1], np.zeros(len(x))
                return focal * np.stack([np.stack([1 / d, -x[:, 0] / d**2, q], -1), np.stack([q, x[:, 2] / d**2, -1 / d], -1)], 1)

            def add(G, y, B, E):
                P = np.zeros((len(y), 3, 6 * nv))
                P[:, :, 6 * vi : 6 * vi + 3] = np.stack([np.cross(np.eye(3)[j], y) for j in range(3)], -1)
                P[:, :, 6 * vi + 3 : 6 * vi + 6] = np.eye(3)
                full = np.concatenate([np.einsum("ij,knj->nik", rot, B), np.einsum("ij,knj->nik", rot, E), P], 2)
                J.append((G @ full).reshape(-1, ns + ne + 6 * nv))

            x, n = local @ rot.T + t, n0 @ rot.T
            xm, nm = lm @ rot.T + t, ln @ rot.T
            ids = np.flatnonzero(o["ok"] & m.ok & ((nm * -xm).sum(1) > 0))
            uvm = see(xm[ids])
            d = (uvm - o["uv"][ids]) / o["sigma"][ids, None]
            wt = 1 / np.sqrt(np.maximum(1, np.linalg.norm(d, axis=1) / 3)) / np.sqrt(len(ids))
            stats[view + "_mark_px"] = round(float(np.linalg.norm(uvm - o["uv"][ids], axis=1).mean()), 2)
            R.append((d * wt[:, None]).ravel())
            if grad:
                add(D(xm[ids]) / o["sigma"][ids, None, None] * wt[:, None, None], lm[ids] @ rot.T, MB[:, ids], ME[:, ids])
            uv = see(x)
            mask = np.zeros((h, w), bool)
            p = see(np.concatenate([x] + [np.tensordot(x[m.tri], np.array(k), ([1], [0])) for k in w3s])).astype(int)
            p = p[(p >= 0).all(1) & (p < [w, h]).all(1)]
            mask[p[:, 1], p[:, 0]] = True
            mask = ndimage.binary_fill_holes(ndimage.binary_closing(mask, iterations=3))
            rim = ndimage.binary_dilation(~mask, iterations=4)
            ij = np.clip(uv.round().astype(int), 0, [w - 1, h - 1])
            c = np.flatnonzero(rim[ij[:, 1], ij[:, 0]])
            q = o["edge"][o["edge"][:, 1] < see(xm[[CHIN_MARK]])[0, 1]]
            if len(q) and len(c):
                dist, a = cKDTree(uv[c]).query(q)
                q, a = q[dist < 25], c[a[dist < 25]]
                nn = np.stack([n[a, 0], -n[a, 2]], 1)
                nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                gap = ((uv[a] - q) * nn).sum(1)
                w2 = 1 / np.sqrt(np.maximum(1, abs(gap) / 12)) / 4 / np.sqrt(max(len(q), 1))
                stats[view + "_edge_px"] = round(float(abs(gap).sum() / max(len(q), 1)), 2)
                R.append(gap * w2)
                if grad and len(a):
                    add(np.einsum("ni,nij->nj", nn, D(x[a]))[:, None] * w2[:, None, None], local[a] @ rot.T, m.basis[:, a], m.expr[:, a])
            if skull:
                it = ij[top]
                over = o["out"][it[:, 1], it[:, 0]] + skull * focal
                sel = over > 0
                i, over = top[sel], over[sel]
                R.append(over * 0.5 / np.sqrt(len(top)))
                if grad and len(i):
                    gy, gx = np.gradient(o["out"])
                    slope = np.stack([gx[it[sel, 1], it[sel, 0]], gy[it[sel, 1], it[sel, 0]]], 1)
                    add(np.einsum("ni,nij->nj", slope, D(x[i]))[:, None] * 0.5 / np.sqrt(len(top)), local[i] @ rot.T, m.basis[:, i], m.expr[:, i])
            R.append(np.array([(xm[m.ok].mean(0)[1] - 1) / 0.05 * 0.1]))
            if grad:
                row = np.zeros((1, ns + ne + 6 * nv))
                row[0, ns + ne + 6 * vi + 4] = 2.0
                J.append(row)
        return np.concatenate(R), (np.concatenate(J) if grad else None), stats

    free = np.r_[np.full(ns, move), np.full(ne, move), np.ones(6 * nv, bool)].astype(bool)
    reg = np.r_[np.full(ns, prior), np.full(ne, prior_face), np.zeros(6 * nv)]
    total = lambda r, z, e: float(r @ r + (prior * (z**2).sum() + prior_face * (e**2).sum() if move else 0))
    t0 = time.time()
    r, J, st = measure(z, e, pose, True)
    c, mu, small = total(r, z, e), 1e-3, 0
    first = {"objective": c, **st}
    for it in range(1, rounds + 1):
        x = np.r_[z, e, np.zeros(6 * nv)]
        lo, hi = np.r_[m.lo, m.elo, np.full(6 * nv, -np.inf)], np.r_[m.hi, np.full(ne, np.inf), np.full(6 * nv, np.inf)]
        g = J.T @ r + (reg * x if move else 0)
        # 端に張り付いた数値のうち、さらに外へ出ようとするものは固定する
        act = free & ~((x <= lo) & (g > 0)) & ~((x >= hi) & (g < 0))
        H = J[:, act].T @ J[:, act] + np.diag(reg[act] if move else np.zeros(act.sum()))
        for _ in range(8):
            d = np.zeros(len(x))
            d[act] = -np.linalg.solve(H + mu * np.diag(np.diag(H) + 1e-9), g[act])
            y = np.clip(x + d, lo, hi)
            z2, e2, p2 = y[:ns], y[ns : ns + ne], {}
            for i, v in enumerate(obs):
                k = d[ns + ne + 6 * i :][:6]
                p2[v] = np.r_[(Rotation.from_rotvec(k[:3]) * Rotation.from_rotvec(pose[v][:3])).as_rotvec(), pose[v][3:] + k[3:]]
            r2, _, s2 = measure(z2, e2, p2, False)
            c2 = total(r2, z2, e2)
            if c2 < c:
                mu = max(mu / 5, 1e-7)
                break
            mu *= 6
        else:
            break
        small = small + 1 if (c - c2) / c < 1e-3 else 0
        z, e, pose, c, st = z2, e2, p2, c2, s2
        if small == 2:
            break
        r, J, _ = measure(z, e, pose, True)
    return {"z": z, "e": e, "pose": pose, "first": first, "last": {"objective": c, **st}, "rounds": it, "seconds": round(time.time() - t0, 1)}


def shape(m, z):
    return m.mean + np.tensordot(z, m.basis, 1)
