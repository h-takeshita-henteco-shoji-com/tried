"""頭を画像に写す → 特徴点と輪郭のずれを測る → 頭の形と向きの数値を直す、を繰り返す。"""

import glob
import json
import os
import time

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from head import BASIS, FACE, HEAD, MEAN, SKIN, SKIN_TRI, dense, normals, place, project, shape

_meta = json.load(open(next(p for p in glob.glob(os.environ["GNM_CACHE_DIR"] + "/**/vit_large/metadata.json", recursive=True) if "landmarks" in p)))
MARK = np.array(_meta["signatures"][0]["tasks"][0]["landmarks"]["landmark_indices"])
# 舌などの見えない点と、頭と別に動く首の点は使わない
ON_SKIN = SKIN[MARK] & (MEAN[MARK, 2] > 0.185)
CHIN = int(np.flatnonzero(SKIN & (abs(MEAN[:, 0]) < 0.004) & (MEAN[:, 1] < -0.06))[np.argmin(np.abs(MEAN[np.flatnonzero(SKIN & (abs(MEAN[:, 0]) < 0.004) & (MEAN[:, 1] < -0.06)), 2] - 0.200))])
MAX_ROUNDS, SMALL = 30, 1e-3


def regions(path):
    """画像を、背景・髪・服・肌に分ける。"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    back = np.abs(im - im[5, 512]).max(2) < 13
    # 影になった肌を背景と取り違えないよう、画像の上端につながる部分だけを背景とする
    lab, _ = ndimage.label(ndimage.binary_erosion(back, iterations=1))
    back = ndimage.binary_dilation(lab == lab[5, 512], iterations=1) & back
    dark = im.max(2) < 95
    lab, n = ndimage.label(dark)
    hair = np.zeros_like(dark)
    for i in range(1, n + 1):
        if (lab == i).sum() > 6000:
            hair |= lab == i
    blue = (im[..., 2] > im[..., 0] + 25) & ~hair
    return {"back": back, "hair": hair, "skin": ~back & ~hair & ~blue}


def observe(folder, views, hidden=None):
    """使う方向の画像だけを開く。hidden は、髪で隠れるため使わない特徴点。"""
    z = np.load(folder / "landmarks.npz")
    cam = json.loads((folder / "camera.json").read_text())
    obs = {}
    for v in views:
        r = regions(folder / "hair" / (v + ".png"))
        uv, s = z[v], z[v + "_sigma"]
        ij = np.clip(uv.round().astype(int), 0, 1023)
        ok = ON_SKIN & r["skin"][ij[:, 1], ij[:, 0]] & ~ndimage.binary_dilation(r["hair"], iterations=4)[ij[:, 1], ij[:, 0]]
        # 目の白目や瞳は肌の区分に入らないことがあるため、髪と背景だけを除く条件に戻す
        ok |= ON_SKIN & ~r["back"][ij[:, 1], ij[:, 0]] & ~ndimage.binary_dilation(r["hair"], iterations=4)[ij[:, 1], ij[:, 0]] & (s < 6)
        if hidden is not None:
            ok &= ~hidden[v]
        edge = r["skin"] & ndimage.binary_dilation(r["back"], iterations=2) & ~ndimage.binary_dilation(r["hair"], iterations=12)
        y, x = np.nonzero(edge)
        obs[v] = {"uv": uv, "sigma": np.maximum(s, 1.0), "ok": ok, "edge": np.stack([x, y], 1).astype(float)[::3]}
    return obs, cam


def outline(v, n, cam, view, S):
    """頭の外側の輪郭に当たる点の番号と、画面での位置。"""
    uv = project(v, cam, view)
    m = np.zeros((1024, 1024), bool)
    p = project(S(v), cam, view).astype(int)
    p = p[(p >= 0).all(1) & (p < 1024).all(1)]
    m[p[:, 1], p[:, 0]] = True
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
    near = ndimage.binary_dilation(~m, iterations=4)
    ij = np.clip(uv.round().astype(int), 0, 1023)
    return np.flatnonzero(SKIN & near[ij[:, 1], ij[:, 0]]), uv


def surface_sampler(v):
    c = v[SKIN_TRI]
    keep = np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1) > 0
    tri = SKIN_TRI[keep]
    w = [(1 / 3, 1 / 3, 1 / 3), (0.7, 0.15, 0.15), (0.15, 0.7, 0.15), (0.15, 0.15, 0.7)]
    return lambda v: np.concatenate([v] + [np.tensordot(v[tri], np.array(k), ([1], [0])) for k in w])


def start_pose(obs, cam):
    pose = np.zeros(7)
    pose[3:6] = np.array(cam["center"]) - (MEAN[MARK[ON_SKIN]].mean(0))
    return pose


def fit(obs, cam, prior, z0=None, move=True, center=None, log=None, max_rounds=MAX_ROUNDS):
    """prior は抑えの強さ。move=False なら形を固定し、向きと位置だけを合わせる。"""
    center = np.zeros(len(HEAD)) if center is None else center
    z = center.copy() if z0 is None else z0.copy()
    pose = start_pose(obs, cam)
    S = surface_sampler(MEAN)
    rows, small, old = [], 0, None
    t0 = time.time()
    reason = "max_rounds"

    def measure(z, pose, grad):
        local = shape(z)
        v = place(local, pose)
        n = normals(v)
        R = np.exp(pose[6]) * Rotation.from_rotvec(pose[:3]).as_matrix()
        r, J, stats = [], [], {}
        for view, o in obs.items():
            a = np.deg2rad(cam["angles"][view])
            eye = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ np.array([0, -cam["distance"], 0]) + np.array(cam["center"])
            facing = np.einsum("ij,ij->i", n[MARK], eye - v[MARK]) > 0
            ids = np.flatnonzero(o["ok"] & facing)
            uv, D = project(v[MARK[ids]], cam, view, True)
            d = (uv - o["uv"][ids]) / o["sigma"][ids, None]
            w = 1 / np.sqrt(np.maximum(1, np.linalg.norm(d, axis=1) / 3))  # 外れた点の影響を抑える
            w = w / np.sqrt(len(ids))
            stats[view + "_mark_px"] = round(float(np.linalg.norm(uv - o["uv"][ids], axis=1).mean()), 2)
            r.append((d * w[:, None]).ravel())
            blocks = [(MARK[ids], D / o["sigma"][ids, None, None] * w[:, None, None], None)]
            # 輪郭: 見本の輪郭の点と、いちばん近い頭の輪郭の点とのずれを、輪郭に直角な向きで測る
            c, all_uv = outline(v, n, cam, view, S)
            chin = all_uv[CHIN, 1]
            e = o["edge"][o["edge"][:, 1] < chin]
            tree = cKDTree(all_uv[c])
            dist, k = tree.query(e)
            good = dist < 40
            e, k = e[good], c[k[good]]
            nn = all_uv[k] - e
            m2 = n[k] @ np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]).T
            nn2 = np.stack([m2[:, 0], -m2[:, 2]], 1)
            nn2 /= np.maximum(np.linalg.norm(nn2, axis=1, keepdims=True), 1e-9)
            q = (nn * nn2).sum(1)
            w2 = 1 / np.sqrt(np.maximum(1, abs(q) / 12)) / 4 / np.sqrt(max(len(e), 1))
            stats[view + "_edge_px"] = round(float(abs(q).sum() / max(len(q), 1)), 2)
            r.append(q * w2)
            _, D2 = project(v[k], cam, view, True)
            blocks.append((k, np.einsum("ni,nij->nj", nn2, D2)[:, None] * w2[:, None, None], None))
            if grad:
                for idx, G, _ in blocks:
                    x = local[idx] @ R.T
                    rot = np.stack([np.cross(np.eye(3)[i], x) for i in range(3)], -1)
                    P = np.concatenate([rot, np.tile(np.eye(3), (len(idx), 1, 1)), x[:, :, None]], 2)
                    cols = [G @ P]
                    if move:
                        cols.insert(0, G @ np.einsum("ij,knj->nik", R, BASIS[:, idx]))
                    J.append(np.concatenate(cols, 2).reshape(-1, sum(x.shape[2] for x in cols)))
        r = np.concatenate(r)
        return r, (np.concatenate(J) if grad else None), stats

    def total(r, z):
        return float(r @ r + prior * ((z - center) ** 2).sum())

    r, J, stats = measure(z, pose, True)
    c = total(r, z)
    mu = 1e-3
    rows.append({"round": 0, "objective": c, **stats, "seconds": 0.0})
    for it in range(1, max_rounds + 1):
        m = len(z) if move else 0
        A = J.T @ J
        b = J.T @ r
        if move:
            A[np.arange(m), np.arange(m)] += prior
            b[:m] += prior * (z - center)
        for _ in range(8):
            d = -np.linalg.solve(A + mu * np.diag(np.diag(A) + 1e-9), b)
            z2 = np.clip(z + d[:m], -3, 3) if move else z
            p2 = pose.copy()
            p2[:3] = (Rotation.from_rotvec(d[m : m + 3]) * Rotation.from_rotvec(pose[:3])).as_rotvec()
            p2[3:] += d[m + 3 :]
            r2, _, s2 = measure(z2, p2, False)
            c2 = total(r2, z2)
            if c2 < c:
                mu = max(mu / 5, 1e-7)
                break
            mu *= 6
        else:
            reason = "no_better_step"
            break
        gain = (c - c2) / c
        z, pose, c = z2, p2, c2
        rows.append({"round": it, "objective": c, **s2, "seconds": round(time.time() - t0, 2)})
        if log:
            log(rows[-1], z, pose)
        small = small + 1 if gain < SMALL else 0
        if small == 2:
            reason = "small_change"
            break
        r, J, _ = measure(z, pose, True)
    return {"z": z, "pose": pose, "rows": rows, "stop": reason}


def distance(points, v, rounds=30, scale=True, tri=SKIN_TRI, face=FACE):
    """見本の顔の点から、作った頭の表面までの距離(mm)。大きさ・向き・位置は合わせてから測る。"""
    points = points - points.mean(0)
    v = v - v[face].mean(0)
    s, up = dense(v, tri, facing=True)
    near = cKDTree(points).query(s)[0] < 0.03
    s, up = s[near], up[near]
    tree = cKDTree(s)
    p = points.copy()
    for _ in range(rounds):
        d, k = tree.query(p)
        w = (d < max(0.004, np.quantile(d, 0.95))).astype(float)
        q = s[k]
        cp, cq = (p * w[:, None]).sum(0) / w.sum(), (q * w[:, None]).sum(0) / w.sum()
        U, D, Vt = np.linalg.svd(((p - cp) * w[:, None]).T @ (q - cq))
        E = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
        R = Vt.T @ E @ U.T
        k = (D * np.diag(E)).sum() / (((p - cp) ** 2).sum(1) * w).sum() if scale else 1.0
        p = (p - cp) @ R.T * k + cq
    # 見本の大きさに戻す
    size = np.linalg.norm(p - p.mean(0), axis=1).mean() / np.linalg.norm(points - points.mean(0), axis=1).mean()
    # 近くの点どうしの間隔が誤差に混ざらないよう、面に直角な向きの距離で測る
    k = tree.query(p)[1]
    return np.abs(((p - s[k]) * up[k]).sum(1)) / size * 1000
