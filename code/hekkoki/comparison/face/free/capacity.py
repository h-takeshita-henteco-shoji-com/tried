"""python capacity.py 出力.csv : 正解の立体に直接合わせ、同じメッシュで「数値だけ」と「頂点を自由に動かす」を比べる予備実験。

メッシュの細かさで届く限界を見るためのもの。絵からは作れない条件なので、手法の採点には使わない。
"""

import csv, sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
import trimesh
import head as gnm, fit_any as A
from fit_head import MARK, ON_SKIN

rng = np.random.default_rng(7)


def sample(v, t, step=0.0008):
    c = v[t]
    n = np.ceil(np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) / step).astype(int).clip(1, 30)
    P, T = [], []
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        m = i + j < k
        a, b = (i[m] + 1 / 3) / k, (j[m] + 1 / 3) / k
        s = np.flatnonzero(n == k)
        P.append(np.einsum("nk,mkd->mnd", np.stack([1 - a - b, a, b], 1), c[s]).reshape(-1, 3))
        T.append(np.repeat(s, m.sum()))
    return np.concatenate(P), np.concatenate(T)


def closest(q, v, t, cache=None):
    P, T = cache or sample(v, t)
    _, k = cKDTree(P).query(q)
    f = T[k]
    c = trimesh.triangles.closest_point(v[t[f]], q)
    return c, f


def fn(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def region(v, t):  # 特徴点が載る顔の前面
    P, T = sample(v, t, 0.0015)
    d, _ = cKDTree(v[MARK[ON_SKIN]]).query(P)
    N = fn(v, t)[T]
    k = (d < 0.004) & (N[:, 1] < 0.2)
    return P[k], N[k]


def err(tp, tn, v, t):
    c, f = closest(tp, v, t)
    d = np.linalg.norm(c - tp, axis=1)
    return d.mean() * 1000, np.percentile(d, 95) * 1000


def edges(t):
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1)
    return np.unique(e, axis=0)


def pairs(v, t, tv, tt, cache, tfn, box, far):
    n = gnm.normals(v, t)
    c, f = closest(v, tv, tt, cache)
    m = tfn[f]
    ok = ((n * m).sum(1) > 0.6) & (np.linalg.norm(c - v, axis=1) < far) & (box.query(v)[0] < 0.012) & (n[:, 1] < 0.3)
    return c, m, ok


def params(M, tv, tt, cache, tfn, box):
    k = len(M.basis)
    z = np.zeros(k)
    w = np.zeros(6)
    B = M.basis.transpose(1, 2, 0)
    for it in range(50):
        v = M.mean + B @ z
        v = v + np.cross(w[:3], v) + w[3:]
        c, m, ok = pairs(v, M.tri, tv, tt, cache, tfn, box, 0.02)
        i = np.flatnonzero(ok)
        G = np.concatenate([np.einsum("nd,ndk->nk", m[i], B[i]), np.cross(v[i], m[i]), m[i]], 1)
        r = ((c - v)[i] * m[i]).sum(1)
        s = 0.0005
        lam = np.r_[np.full(k, 1e9 if it < 12 else max(0.05, 3 * 0.8 ** (it - 12))), np.full(6, 1e-9)]
        x0 = np.r_[z, w]
        H = G.T @ G / s**2 / len(i) + np.diag(lam + 1e-9)
        g = G.T @ r / s**2 / len(i) - lam * x0
        d = np.linalg.solve(H, g)
        z = np.clip(z + 0.5 * d[:k], M.lo, M.hi)
        w += d[k:]
    v = M.mean + B @ z
    return v + np.cross(w[:3], v) + w[3:]


def free(v, t, tv, tt, cache, tfn, box):
    E = edges(t)
    n = len(v)
    D = sparse.csr_matrix((np.r_[np.ones(len(E)), -np.ones(len(E))], (np.tile(np.arange(len(E)), 2), E.T.ravel())), shape=(len(E), n))
    L = D.T @ D
    for a in [30, 10, 3, 1, 0.5, 0.3, 0.3, 0.3]:
        c, m, ok = pairs(v, t, tv, tt, cache, tfn, box, 0.01)
        W = sparse.diags(ok.astype(float))
        S = splu((W + a * L + 1e-6 * sparse.identity(n)).tocsc())
        v = v + S.solve(ok[:, None] * (c - v))
    return v


Ms = {k: A.load(k) for k in ("mh", "mhr")}
raw = A.split
A.split = lambda v, t: (sparse.identity(len(v)).tocsr(), t)
Ms["mh_raw"] = A.load("mh")
A.split = raw
G = A.load("gnm")


def cnt(v, t, mark):
    q = mark[0] @ v
    n = gnm.normals(v, t)
    k = (cKDTree(q[mark[1]]).query(v)[0] < 0.004) & (n[:, 1] < 0.2)
    k &= np.isin(np.arange(len(v)), np.unique(t))
    E = edges(t)
    e = E[k[E].all(1)]
    return int(k.sum()), round(float(np.median(np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)) * 1000), 2)


for k, M in {**Ms, "gnm": G}.items():
    print(k, "顔の前面の頂点", *cnt(M.mean, M.tri, (M.mark, M.ok & ON_SKIN)), "形の数値", len(M.basis), flush=True)
res = {}
for s in range(4):
    z = rng.normal(size=len(G.basis))
    tv = G.mean + np.tensordot(z, G.basis, 1)
    tt = G.tri
    cache = sample(tv, tt)
    tfn = fn(tv, tt)
    tp, tn = region(tv, tt)
    box = cKDTree(tp)
    for k, M in Ms.items():
        p = params(M, tv, tt, cache, tfn, box)
        f = free(p, M.tri, tv, tt, cache, tfn, box)
        near = box.query(f[M.tri].mean(1))[0] < 0.003
        flip = 100 * float(((fn(p, M.tri) * fn(f, M.tri)).sum(1) < 0)[near].mean())
        r = (*err(tp, tn, M.mean, M.tri), *err(tp, tn, p, M.tri), *err(tp, tn, f, M.tri), flip)
        res.setdefault(k, []).append(r)
        print(s, k, *[f"{x:.2f}" for x in r], flush=True)
for k, r in res.items():
    print(k, "平均: 標準/95%, 数値/95%, 自由/95%, 反転", *[f"{x:.2f}" for x in np.mean(r, 0)])
names = {"mh_raw": "MakeHuman", "mh": "MakeHuman(細分化)", "mhr": "MHR"}
with open(sys.argv[1], "w") as fp:
    w = csv.writer(fp)
    w.writerow(["model", "face_vertices", "start_mm", "parameters_mm", "free_mm", "free_flipped_percent"])
    for k, r in res.items():
        a = np.mean(r, 0)
        w.writerow([names[k], cnt(Ms[k].mean, Ms[k].tri, (Ms[k].mark, Ms[k].ok & ON_SKIN))[0], *[round(float(a[i]), 2) for i in (0, 2, 4, 6)]])
