"""カメラの位置が分からない画像に、頭の形と表情を分けて合わせる。向きと位置は画像ごとに求める。"""

import json
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from fit_head import CHIN, MARK, ON_SKIN, surface_sampler
from head import BASIS, HEAD, MEAN, SKIN, axes, g, normals

EXPR = axes(np.asarray(g.expression_basis, float))
TURN = {"front": 0, "front2": 0, "oblique": 45, "side": 90, "reverse": -45, "half": 22}


def person(folder):
    """人物ごとの値。見本のフォルダに hair.json が無ければ、さよの値を使う"""
    p = Path(folder) / "hair.json"
    return json.loads(p.read_text()) if p.exists() else {}


def regions(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    corner = np.concatenate([im[:40, :60].reshape(-1, 3), im[:40, -60:].reshape(-1, 3)])
    # 背景のざらつきが大きい画像ほど、背景とみなす色の幅を広げる
    spread = np.quantile(np.abs(corner - np.median(corner, 0)).max(1), 0.98)
    back = np.abs(im - np.median(corner, 0)).max(2) < np.clip(spread * 2.2, 13, 30)
    lab, _ = ndimage.label(ndimage.binary_opening(back, iterations=2))
    top = np.unique(lab[3, :])
    back = ndimage.binary_dilation(np.isin(lab, top[top > 0]), iterations=2) & back
    if spread > 6:  # ざらついた背景に残る小さな穴を埋める
        lab, n = ndimage.label(~back)
        back |= (np.bincount(lab.ravel()) < 0.01 * back.size)[lab] & (lab > 0)
    dark = ndimage.gaussian_filter(im.max(2).astype(float), 2) < 112
    if person(Path(path).parents[1]).get("gray"):  # 白髪: 明るくても、肌より色みの少ない所を髪とみなす
        soft = np.stack([ndimage.gaussian_filter(im[..., i].astype(float), 3) for i in range(3)], -1)
        dark |= (soft.max(2) < 150) & (soft[..., 0] - soft[..., 2] < 0.27 * soft[..., 0]) & ~back
    for poly in person(Path(path).parents[1]).get("clear", {}).get(Path(path).stem, []):  # 髪ではないのに暗く写った所(剃った頭頂部、あごの影)を外す
        area = Image.new("1", dark.shape[::-1])
        ImageDraw.Draw(area).polygon([tuple(q) for q in poly], fill=1)
        dark &= ~np.asarray(area)
    lab, n = ndimage.label(dark)
    size = np.bincount(lab.ravel())
    hair = (size > 0.012 * dark.size)[lab] & (lab > 0)
    return back, hair


def observe(folder, views, near=12):
    z = np.load(folder / "landmarks.npz")
    obs = {}
    for v in views:
        back, hair = regions(folder / "hair" / (v + ".png"))
        h, w = back.shape
        uv, s = z[v], z[v + "_sigma"]
        ij = np.clip(uv.round().astype(int), 0, [w - 1, h - 1])
        wide = ndimage.binary_dilation(hair, iterations=4)
        ok = ON_SKIN & ~wide[ij[:, 1], ij[:, 0]] & ~back[ij[:, 1], ij[:, 0]] & (s < 9)
        edge = ~back & ~hair & ndimage.binary_dilation(back, iterations=2) & ~ndimage.binary_dilation(hair, iterations=near)
        # ほつれ毛を輪郭と数えないよう、肌の色に接する所だけを残す
        im = np.asarray(Image.open(folder / "hair" / (v + ".png")).convert("RGB")).astype(int)
        flesh = ndimage.binary_opening((im[..., 0] > 105) & (im[..., 0] - im[..., 2] > 26), iterations=4)
        edge &= ndimage.binary_dilation(flesh, iterations=6)
        y, x = np.nonzero(edge)
        # 髪を含む外形からの距離(外側が正)。細いほつれ毛は除く
        solid = ndimage.binary_opening(ndimage.binary_fill_holes(~back), iterations=7)
        out = ndimage.distance_transform_edt(~solid) - ndimage.distance_transform_edt(solid)
        obs[v] = {"out": ndimage.gaussian_filter(out, 2), "uv": uv, "sigma": np.maximum(s, 1.0), "ok": ok, "edge": np.stack([x, y], 1).astype(float)[::3], "size": (w, h)}
    return obs


def fit(obs, focal, prior=0.01, prior_face=0.03, smile=True, rounds=40, skull=0.0):
    """skull は、頭が髪の外形より何m内側に収まるか。0なら使わない。"""
    z, e = np.zeros(len(HEAD)), np.zeros(len(EXPR) if smile else 0)
    pose = {}
    for v, o in obs.items():
        r = Rotation.from_euler("z", TURN[v], degrees=True).as_rotvec()
        c = Rotation.from_rotvec(r).apply(MEAN[MARK[ON_SKIN]].mean(0))
        m = o["uv"][o["ok"]].mean(0)
        pose[v] = np.r_[r, (m[0] - o["size"][0] / 2) / focal - c[0], 1 - c[1], -(m[1] - o["size"][1] / 2) / focal - c[2]]
    S, t0 = surface_sampler(MEAN), time.time()
    TOP = np.flatnonzero(SKIN & (MEAN[:, 2] > 0.33))[::5]
    ns, ne = len(z), len(e)

    def shape(z, e):
        return MEAN + np.tensordot(z, BASIS, 1) + (np.tensordot(e, EXPR, 1) if ne else 0)

    def measure(z, e, pose, grad):
        local = shape(z, e)
        n0 = normals(local)
        R, J, stats = [], [], {}
        for vi, (view, o) in enumerate(obs.items()):
            rot = Rotation.from_rotvec(pose[view][:3]).as_matrix()
            x = local @ rot.T + pose[view][3:]
            n = n0 @ rot.T
            w, h = o["size"]
            uv = np.stack([w / 2 + focal * x[:, 0] / x[:, 1], h / 2 - focal * x[:, 2] / x[:, 1]], 1)

            def D(i):
                d, q = x[i, 1], np.zeros(len(i))
                return focal * np.stack([np.stack([1 / d, -x[i, 0] / d**2, q], -1), np.stack([q, x[i, 2] / d**2, -1 / d], -1)], 1)

            ids = np.flatnonzero(o["ok"] & ((n[MARK] * -x[MARK]).sum(1) > 0))
            k = MARK[ids]
            d = (uv[k] - o["uv"][ids]) / o["sigma"][ids, None]
            wt = 1 / np.sqrt(np.maximum(1, np.linalg.norm(d, axis=1) / 3)) / np.sqrt(len(ids))
            stats[view + "_mark_px"] = round(float(np.linalg.norm(uv[k] - o["uv"][ids], axis=1).mean()), 2)
            R.append((d * wt[:, None]).ravel())
            blocks = [(k, D(k) / o["sigma"][ids, None, None] * wt[:, None, None])]
            m = np.zeros((h, w), bool)
            p = S(x)
            p = np.stack([w / 2 + focal * p[:, 0] / p[:, 1], h / 2 - focal * p[:, 2] / p[:, 1]], 1).astype(int)
            p = p[(p >= 0).all(1) & (p < [w, h]).all(1)]
            m[p[:, 1], p[:, 0]] = True
            m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
            rim = ndimage.binary_dilation(~m, iterations=4)
            ij = np.clip(uv.round().astype(int), 0, [w - 1, h - 1])
            c = np.flatnonzero(SKIN & rim[ij[:, 1], ij[:, 0]])
            q = o["edge"][o["edge"][:, 1] < uv[CHIN, 1]]
            if len(q) and len(c):
                dist, a = cKDTree(uv[c]).query(q)
                q, a = q[dist < 25], c[a[dist < 25]]
                nn = np.stack([n[a, 0], -n[a, 2]], 1)
                nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                gap = ((uv[a] - q) * nn).sum(1)
                w2 = 1 / np.sqrt(np.maximum(1, abs(gap) / 12)) / 4 / np.sqrt(max(len(q), 1))
                stats[view + "_edge_px"] = round(float(abs(gap).sum() / max(len(q), 1)), 2)
                R.append(gap * w2)
                blocks.append((a, np.einsum("ni,nij->nj", nn, D(a))[:, None] * w2[:, None, None]))
            if skull:
                ij = np.clip(uv[TOP].round().astype(int), 0, [w - 1, h - 1])
                over = o["out"][ij[:, 1], ij[:, 0]] + skull * focal
                sel = over > 0
                i, over = TOP[sel], over[sel]
                gy, gx = np.gradient(o["out"])
                slope = np.stack([gx[ij[sel, 1], ij[sel, 0]], gy[ij[sel, 1], ij[sel, 0]]], 1)
                w3 = 0.5 / np.sqrt(len(TOP))
                stats[view + "_skull_px"] = round(float(over.sum() / len(TOP)), 2)
                R.append(over * w3)
                if len(i):
                    blocks.append((i, np.einsum("ni,nij->nj", slope, D(i))[:, None] * w3))
            if grad:
                for i, G in blocks:
                    y = local[i] @ rot.T
                    P = np.zeros((len(i), 3, 6 * len(obs)))
                    P[:, :, 6 * vi : 6 * vi + 3] = np.stack([np.cross(np.eye(3)[j], y) for j in range(3)], -1)
                    P[:, :, 6 * vi + 3 : 6 * vi + 6] = np.eye(3)
                    cols = [np.einsum("ij,knj->nik", rot, BASIS[:, i])]
                    if ne:
                        cols.append(np.einsum("ij,knj->nik", rot, EXPR[:, i]))
                    cols.append(P)
                    J.append((G @ np.concatenate(cols, 2)).reshape(-1, ns + ne + 6 * len(obs)))
            R.append(np.array([(x[MARK].mean(0)[1] - 1) / 0.05 * 0.1]))  # カメラまでの距離は約1mと仮定する
            if grad:
                row = np.zeros((1, ns + ne + 6 * len(obs)))
                row[0, ns + ne + 6 * vi + 4] = 2.0
                J.append(row)
        return np.concatenate(R), (np.concatenate(J) if grad else None), stats

    reg = np.r_[np.full(ns, prior), np.full(ne, prior_face), np.zeros(6 * len(obs))]
    total = lambda r, z, e: float(r @ r + prior * (z**2).sum() + prior_face * (e**2).sum())
    r, J, st = measure(z, e, pose, True)
    c, mu, small = total(r, z, e), 1e-3, 0
    first = {"objective": c, **st}
    for it in range(1, rounds + 1):
        H, b = J.T @ J + np.diag(reg), J.T @ r + reg * np.r_[z, e, np.zeros(6 * len(obs))]
        for _ in range(8):
            d = -np.linalg.solve(H + mu * np.diag(np.diag(H) + 1e-9), b)
            z2, e2 = np.clip(z + d[:ns], -3, 3), e + d[ns : ns + ne]
            p2 = {}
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
