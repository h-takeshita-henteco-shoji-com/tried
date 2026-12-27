"""数値で合わせた頭から始めて、頂点を少しずつ動かす。GNM と MakeHuman の両方に使う。

手がかりは、特徴点と輪郭(V1)、それに肌の明暗(V2)。隣の頂点との動きの差を抑え、抑えを順にゆるめる。
"""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "family")]
import fit_any as A
import head as gnm
from fit_head import MARK, ON_SKIN

STEPS = (100, 30, 10, 3, 1, 1, 1)  # 抑えの強さの倍率。広い範囲から狭い範囲へ
STIFF = 4.0  # まぶたと唇の抑えの倍率
MIRROR = 0.3  # 左右の奥行きをそろえる条件の強さ(抑えの強さとの比)


def cross(v):
    o = np.zeros(len(v))
    return np.stack([np.stack([o, -v[:, 2], v[:, 1]], 1), np.stack([v[:, 2], o, -v[:, 0]], 1), np.stack([-v[:, 1], v[:, 0], o], 1)], 1)


class Mesh:
    """fit_any の頭に、頂点を動かすための情報を足す。S は、動かす頂点から細分化した頂点への対応。"""

    def __init__(self, name):
        kept = {}
        real = A.split

        def split(v, tri):
            kept["tri"] = tri
            S, t = real(v, tri)
            kept["S"] = S
            return S, t

        A.split = split
        self.m = m = A.load(name)
        A.split = real
        self.S = kept.get("S", sparse.identity(len(m.mean), format="csr"))
        self.tri = kept.get("tri", m.tri)
        n = self.n = self.S.shape[1]
        base = m.mean[:n]
        e = np.sort(np.concatenate([self.tri[:, [0, 1]], self.tri[:, [1, 2]], self.tri[:, [2, 0]]]), 1)
        self.edge = e = np.unique(e, axis=0)
        length = np.linalg.norm(base[e[:, 0]] - base[e[:, 1]], axis=1)
        # 特徴点の番号を使い、GNMとMakeHumanに同じ決め方で部位を付ける
        at = m.mark @ m.mean
        near = np.flatnonzero(m.ok & ON_SKIN)
        d, k = cKDTree(at[near]).query(base)
        used = np.zeros(n, bool)
        used[np.unique(self.tri)] = True
        self.front = used & (d < 0.012)
        lip = np.zeros(len(MARK), bool)
        for g in ("upper_lip", "lower_lip"):
            lip |= gnm.g.vertex_group_mask(g)[MARK]
        self.lip = used & lip[near[k]] & (d < 0.006)
        self.eye = np.zeros(n, bool)
        self.eye_near = np.zeros(n, bool)
        for s in (-1, 1):
            q = gnm.MEAN[MARK]
            c = at[m.ok & (abs(q[:, 0] - s * A.PUPIL) < 0.02) & (abs(q[:, 2] - A.PUPIL_Z) < 0.011) & (q[:, 1] < -0.05)].mean(0)
            r = lambda a, b: ((base[:, 0] - c[0]) / a) ** 2 + ((base[:, 2] - c[2]) / b) ** 2 < 1
            self.eye |= self.front & r(0.019, 0.010)
            self.eye_near |= self.front & r(0.022, 0.014)
        stiff = np.where(self.lip | self.eye_near, STIFF, 1.0)
        D = sparse.csr_matrix((np.r_[np.ones(len(e)), -np.ones(len(e))], (np.tile(np.arange(len(e)), 2), e.T.ravel())), shape=(len(e), n))
        # 伸び縮み: 辺の両端の動きの差 ÷ 辺の長さ
        G = D.T @ sparse.diags(stiff[e].mean(1)) @ D / (length**2).sum()
        # 曲がり: まわりの平均との差。5mmの広さで1つにそろえる
        deg = np.bincount(e.ravel(), minlength=n).clip(1)
        l2 = np.bincount(e.ravel(), np.repeat(length**2, 2), minlength=n) / deg
        W = sparse.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n))
        L = sparse.diags(4 / l2.clip(1e-10)) @ (sparse.diags(1 / deg) @ W - sparse.identity(n))
        B = L.T @ sparse.diags(stiff * l2 * used) @ L * 0.005**2 / l2[used].sum()
        one = sparse.kron(G + B, sparse.identity(3), format="csc")
        flip = cKDTree(base[self.front]).query(base[self.front] * [-1, 1, 1])
        i = np.flatnonzero(self.front)[flip[0] < 0.002]
        j = np.flatnonzero(self.front)[flip[1][flip[0] < 0.002]]
        M = sparse.csr_matrix((np.r_[np.ones(len(i)), -np.ones(len(i))], (np.tile(np.arange(len(i)), 2), np.r_[i, j] * 3 + 1)), shape=(len(i), 3 * n)) / 0.003
        self.smooth = one + MIRROR * 1e-2 * (M.T @ M) / len(i) + 1e-3 * sparse.identity(3 * n) / n
        self.lift = sparse.kron(self.S, sparse.identity(3), format="csr")

    def shapes(self, z, e):
        m = self.m
        return m.mean + np.tensordot(z, m.basis, 1), np.tensordot(e, m.expr, 1)


def light(n):
    x, y, z = n.T
    o = np.ones(len(n))
    B = np.stack([o, x, y, z, x * y, x * z, y * z, x * x - y * y, 3 * z * z - 1], 1)
    q = np.zeros(len(n))
    G = np.stack([np.stack(c, 1) for c in ((q, q, q), (o, q, q), (q, o, q), (q, q, o), (y, x, q), (z, q, x), (q, z, y), (2 * x, -2 * y, q), (q, q, 6 * z))], 1)
    return B, G


def picture(folder, view, blur=2.0):
    im = np.asarray(Image.open(Path(folder) / "hair" / (view + ".png")).convert("RGB")).astype(float) / 255
    lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    return np.stack([ndimage.gaussian_filter(lin[..., k], blur) for k in range(3)], -1)


def vertex_normals(v, tri):
    c = v[tri]
    N = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    o = np.zeros_like(v)
    for i in range(3):
        np.add.at(o, tri[:, i], N)
    size = np.maximum(np.linalg.norm(o, axis=1), 1e-15)
    return o / size[:, None], size


def move(M, h, obs, focal, folder=None, smooth=300.0, shade=0.0, steps=STEPS):
    """h は fit_any.fit の結果。動かす頂点ごとの移動量(m)を返す。"""
    m, n = M.m, M.n
    neutral, face = M.shapes(h["z"], h["e"])
    u = np.zeros((n, 3))
    if shade:
        images = {v: picture(folder, v) for v in obs}
    for step in steps:
        lam = smooth * step
        H, b = lam * M.smooth, -lam * (M.smooth @ u.ravel())
        local = neutral + face + M.S @ u
        n0 = gnm.normals(local, m.tri)
        lm, ln = m.mark @ local, m.mark @ n0
        stats = {}
        for view, o in obs.items():
            rot, t = Rotation.from_rotvec(h["pose"][view][:3]).as_matrix(), h["pose"][view][3:]
            w, hh = o["size"]
            see = lambda x: np.stack([w / 2 + focal * x[:, 0] / x[:, 1], hh / 2 - focal * x[:, 2] / x[:, 1]], 1)

            def D(x):
                d, q = x[:, 1], np.zeros(len(x))
                return focal * np.stack([np.stack([1 / d, -x[:, 0] / d**2, q], -1), np.stack([q, x[:, 2] / d**2, -1 / d], -1)], 1) @ rot

            def add(G, r, P):
                """G: (点, 式, 3)、r: (点, 式)、P: 点を細分化した頂点で表す行列"""
                nonlocal H, b
                k, q = G.shape[:2]
                rows = np.repeat(np.arange(k * q), 3)
                cols = np.repeat(np.arange(k)[:, None], q * 3, 1).ravel() * 3 + np.tile(np.arange(3), k * q)
                J = sparse.csr_matrix((G.ravel(), (rows, cols)), shape=(k * q, 3 * k)) @ sparse.kron(P, sparse.identity(3), format="csr") @ M.lift
                H = H + J.T @ J
                b = b - J.T @ r.ravel()

            x, xm, nm = local @ rot.T + t, lm @ rot.T + t, ln @ rot.T
            ids = np.flatnonzero(o["ok"] & m.ok & ((nm * -xm).sum(1) > 0))
            d = (see(xm[ids]) - o["uv"][ids]) / o["sigma"][ids, None]
            wt = 1 / np.sqrt(np.maximum(1, np.linalg.norm(d, axis=1) / 3)) / np.sqrt(len(ids))
            add(D(xm[ids]) / o["sigma"][ids, None, None] * wt[:, None, None], d * wt[:, None], m.mark[ids])
            stats[view] = round(float(np.linalg.norm(see(xm[ids]) - o["uv"][ids], axis=1).mean()), 2)
            # 輪郭
            uv = see(x)
            mask = np.zeros((hh, w), bool)
            w3s = [(1 / 3, 1 / 3, 1 / 3), (0.7, 0.15, 0.15), (0.15, 0.7, 0.15), (0.15, 0.15, 0.7)]
            p = see(np.concatenate([x] + [np.tensordot(x[m.tri], np.array(k), ([1], [0])) for k in w3s])).astype(int)
            p = p[(p >= 0).all(1) & (p < [w, hh]).all(1)]
            mask[p[:, 1], p[:, 0]] = True
            mask = ndimage.binary_fill_holes(ndimage.binary_closing(mask, iterations=3))
            rim = ndimage.binary_dilation(~mask, iterations=4)
            ij = np.clip(uv.round().astype(int), 0, [w - 1, hh - 1])
            used = np.zeros(len(x), bool)
            used[np.unique(m.tri)] = True
            c = np.flatnonzero(used & rim[ij[:, 1], ij[:, 0]])
            q = o["edge"][o["edge"][:, 1] < see(xm[[A.CHIN_MARK]])[0, 1]]
            if len(q) and len(c):
                dist, a = cKDTree(uv[c]).query(q)
                q, a = q[dist < 25], c[a[dist < 25]]
                nn = np.stack([(n0 @ rot.T)[a, 0], -(n0 @ rot.T)[a, 2]], 1)
                nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                gap = ((uv[a] - q) * nn).sum(1)
                w2 = 1 / np.sqrt(np.maximum(1, abs(gap) / 12)) / 4 / np.sqrt(max(len(q), 1))
                pick = sparse.csr_matrix((np.ones(len(a)), (np.arange(len(a)), a)), shape=(len(a), len(x)))
                add(np.einsum("ni,nij->nj", nn, D(x[a]))[:, None] * w2[:, None, None], (gap * w2)[:, None], pick)
                stats[view + "_edge"] = round(float(abs(gap).mean()), 2)
            if shade:
                J, r, k = shading(M, local[:n], x[:n], rot, see, images[view], o)
                H = H + shade * (J.T @ J)
                b = b - shade * (J.T @ r)
                stats[view + "_shade"] = round(float(np.sqrt((r**2).sum())), 4)
        u = u + splu(H.tocsc()).solve(b).reshape(-1, 3)
    return u, stats


def shading(M, local, x, rot, see, im, o):
    """肌の明暗と、面の傾きから計算した明暗の差。8mmより広い明るさの差は除く。"""
    n0, size = vertex_normals(local, M.tri)
    nc = n0 @ rot.T
    uv = see(x)
    h, w = im.shape[:2]
    ij = uv.round().astype(int)
    inside = (ij >= 4).all(1) & (ij < [w - 4, h - 4]).all(1)
    ij = ij.clip(0, [w - 1, h - 1])
    # 手前の面に隠れた頂点を除く
    c = x[M.tri]
    ws = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1, 7) if a + b <= 1])
    pts = np.einsum("kp,fpd->fkd", ws, c[M.front[M.tri].any(1)]).reshape(-1, 3)
    pij = see(pts).round().astype(int).clip(0, [w - 1, h - 1])
    buf = np.full((h, w), 9.0)
    np.minimum.at(buf, (pij[:, 1], pij[:, 0]), pts[:, 1])
    buf = ndimage.minimum_filter(buf, 3)
    toward = -(nc * x).sum(1) / np.linalg.norm(x, axis=1)
    ok = M.front & inside & (toward > 0.35) & (x[:, 1] < buf[ij[:, 1], ij[:, 0]] + 0.004) & ~M.eye & ~M.lip
    rgb = np.stack([ndimage.map_coordinates(im[..., k], [uv[:, 1], uv[:, 0]], order=1, mode="nearest") for k in range(3)], 1)
    grey = rgb.mean(1)
    ok &= o["out"][ij[:, 1], ij[:, 0]] < -6
    mid = np.median(grey[ok])
    hue = rgb[:, 0] / rgb.sum(1).clip(1e-6)
    ok &= (grey > 0.45 * mid) & (abs(hue - np.median(hue[ok])) < 0.05)
    k = np.flatnonzero(ok)
    I = grey[k] / mid
    B, G = light(nc[k])
    wt = np.ones(len(k))
    for _ in range(10):  # 照明の推定。外れた点の影響を抑える
        coef = np.linalg.solve(B.T @ (B * wt[:, None]) + 1e-3 * len(k) * np.diag(np.r_[0, np.ones(8)]), B.T @ (I * wt))
        rest = I - B @ coef
        wt = 1 / np.maximum(1, abs(rest) / 0.05)
    tree = cKDTree(local[k])
    pair = tree.query_pairs(0.016, output_type="ndarray")
    g = np.exp(-(((local[k[pair[:, 0]]] - local[k[pair[:, 1]]]) ** 2).sum(1)) / 2 / 0.008**2)
    W = sparse.csr_matrix((np.r_[g, g, np.ones(len(k))], (np.r_[pair[:, 0], pair[:, 1], np.arange(len(k))], np.r_[pair[:, 1], pair[:, 0], np.arange(len(k))])), shape=(len(k), len(k)))
    wide = (W @ rest) / np.asarray(W.sum(1)).ravel()
    r = B @ coef + wide - I  # 計算した明暗 - 画像の明暗
    wt = 1 / np.sqrt(np.maximum(1, abs(r) / 0.03)) / np.sqrt(len(k))
    # 面の向きは、まわりの三角形の頂点で決まる
    grad = np.einsum("nki,k->ni", G, coef) @ rot
    q = (grad - (grad * n0[k]).sum(1, keepdims=True) * n0[k]) / size[k, None] * wt[:, None]
    back = np.full(M.n, -1)
    back[k] = np.arange(len(k))
    v = local[M.tri]
    ab, ac = cross(v[:, 1] - v[:, 0]), cross(v[:, 2] - v[:, 0])
    dv = [ac - ab, -ac, ab]
    R, C, V = [], [], []
    for i in range(3):
        s = np.flatnonzero(back[M.tri[:, i]] >= 0)
        row = back[M.tri[s, i]]
        for j in range(3):
            val = np.einsum("ni,nij->nj", q[row], dv[j][s])
            R.append(np.repeat(row, 3))
            C.append((M.tri[s, j][:, None] * 3 + np.arange(3)).ravel())
            V.append(val.ravel())
    J = sparse.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), shape=(len(k), 3 * M.n))
    return J, r * wt, k


def still(m, v):
    """形を固定した頭。向きと位置だけを合わせるときに使う。"""
    return replace(m, mean=v, basis=m.basis[:1] * 0, expr=m.expr[:1] * 0, lo=m.lo[:1], hi=m.hi[:1], elo=m.elo[:1])
