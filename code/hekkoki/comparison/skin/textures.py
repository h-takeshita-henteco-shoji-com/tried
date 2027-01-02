"""python textures.py gnm|mh 見本 写した結果のフォルダ(paint) design.npz 出力先 [CC0の肌.png] : 肌の色の画像 S0〜S3 を作る。

S0 今の肌 / S1 見本の絵を貼る / S2 CC0の肌 / S3 大まかな色はS1、細かいむらはS2。顔用の環境で実行する。
斜めの画像は開かない。環境変数 EYES=1 を付けると、目元を直した版を作る(絵を特徴点に合わせてずらし、まつげと二重の線を消す)。
さらに FINISH=1 を付けると、鼻の穴の暗さを戻し、下まぶたの色をまわりに近づける。S1 のほかに、眉を薄くした S1hair も出す。
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial.transform import Rotation

import features
import fit_photo as P
import heads
from head import dense, normals

F, N = 2070, 4096
CLAY, HAIR = np.array([0.68, 0.38, 0.234]), np.array([0.019, 0.011, 0.012])
CONTRAST = 1.35  # 描画の色変換で差が弱まる分を戻す。paint.py と同じ値
DELIGHT = 0.9
EYES, FINISH = bool(os.environ.get("EYES")), bool(os.environ.get("FINISH"))
AGE = bool(os.environ.get("AGE"))  # 年配の肌。しわ、目じり、涙袋の濃淡を残す
MIDDLE = float(os.environ.get("MIDDLE", 0.1 if AGE else 0.6))  # しわやくぼみの影を弱める割合
BROAD = float(os.environ.get("BROAD", 0))  # 頬のくぼみなど、広い影を弱める割合
family, ref, paint, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[5])
D = np.load(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
encode = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - 0.055)
blur = ndimage.gaussian_filter
H = heads.load(family, paint)
z = np.load(ref / "landmarks.npz")
if family == "gnm":  # 微笑みの量は保存していないので、同じ計算をして求める
    h = P.fit(P.observe(ref, ["front", "side"], 5), F, skull=0.008)
    assert np.abs(h["z"] - np.load(paint / "shape.npy")).max() < 1e-6
    H.posed = H.neutral + np.tensordot(h["e"], P.EXPR, 1)
nn = normals(H.posed, H.tri)


def art(view):
    """肌の色を取る絵。しわを足した絵(skin/)があれば、そちらを使う"""
    p = ref / "skin" / (view + ".png")
    return p if p.exists() else ref / "hair" / (view + ".png")


def picture(view):
    """絵を読み、髪・背景・着物・鼻の穴・目の中を除いた肌の範囲を決める"""
    path = ref / "hair" / (view + ".png")
    im, feat = features.read(art(view), z[view], sides=(-1, 1) if view == "front" else (), unit=None if view == "front" else 144.2)
    back, hair = P.regions(path)
    u = feat["unit"]
    lum = im.mean(2)
    fine = (ndimage.grey_closing(blur(lum, 0.5), 9) - blur(lum, 0.5)) > 9  # 肌にかかった細い毛
    near = ndimage.distance_transform_edt(~hair) < u * 0.45
    if AGE:  # 目じりと額のしわを、ほつれ毛と取り違えない。横の絵では、目じりの後ろだけ
        ey, ex = np.mgrid[: lum.shape[0], : lum.shape[1]]
        e0 = z[view][features.EYE[-1]].mean(0)
        ahead = True if view == "front" else (ex > e0[0] - u * 0.92) & (ey > e0[1] - u * 0.30) & (ey < e0[1] + u * 0.25)  # 目の高さの帯だけ。上下は、ほつれ毛やもみあげが写る
        near &= (ndimage.distance_transform_edt(~hair) < u * (0.28 if view == "front" else 0.10)) | ~np.broadcast_to(ahead, near.shape)
    if EYES:  # 眉尻の薄い毛を、髪のほつれと取り違えて消すとまだらになる
        near &= ~ndimage.binary_dilation(feat["brow"] > 0.05, iterations=int(u * 0.14))
    bad = back | ndimage.binary_dilation(hair, iterations=9) | (ndimage.binary_dilation(fine, iterations=2) & near)
    flesh = ndimage.binary_opening((im[..., 0] > 70) & (im[..., 0] - im[..., 2] > 14), iterations=2)
    bad |= ~flesh & (np.arange(len(lum))[:, None] > z[view][:, 1].max() - u * 0.2)
    yy, xx = np.mgrid[: lum.shape[0], : lum.shape[1]]
    if view == "front":  # 眉は、髪に近くても残す
        bad &= ~(ndimage.binary_dilation(feat["brow"] > 0.1, iterations=3) & ~ndimage.binary_dilation(hair, iterations=3))
    lip = z[view][features.LIP]
    c = lip.mean(0)
    # 鼻の穴: 口の少し上にある暗い所
    box = (yy < lip[:, 1].min() - u * 0.02) & (yy > c[1] - u * 0.72) & (np.abs(xx - c[0]) < u * 0.42)
    local = ndimage.median_filter(lum, int(u * 0.3) | 1)
    bad |= ndimage.binary_dilation(box & (lum < local * 0.70), iterations=4)
    # 口角の影: 唇の外側で、まわりより暗い所。立体の口角とずれると黒い点に見える
    around = ndimage.binary_dilation(feat["lip"], iterations=9) & ~ndimage.binary_erosion(feat["lip"], iterations=1)
    corner = np.abs(xx - c[0]) > np.ptp(lip[:, 0]) * 0.38
    bad |= ndimage.binary_dilation(around & corner & (blur(lum, 0.7) < local * 0.80), iterations=2)
    eyes = np.zeros_like(bad)
    if view == "front":
        for s in (-1, 1):
            q = z[view][features.EYE[s] & (np.abs(features.P[:, 2] - features.EZ) < 0.0065)]
            m, half = q.mean(0), np.ptp(q[:, 0]) / 2
            eyes |= ((xx - m[0]) / (half * (0.60 if AGE else 0.96))) ** 2 + ((yy - m[1]) / (u * 0.07)) ** 2 < 1
            if EYES:  # まぶたに残る、まつげ・二重の線・目じりの影。閉じたときに切れ端として見える
                reach = np.where((xx - m[0]) * s > 0, 0.56, 1.2) if AGE else 1.35  # 年配の肌では、目じりより外のしわを残す
                lid = (np.abs(xx - m[0]) < half * reach) & (yy > m[1] - u * 0.17) & (yy < m[1] + u * 0.13)
                wide = ndimage.percentile_filter(lum, 70, size=int(u * 0.22) | 1)
                eyes |= ndimage.binary_dilation(lid & (blur(lum, 0.7) < wide * 0.86), iterations=2)
    else:
        q = z[view][features.EYE[-1]] if np.isfinite(z[view]).all() else z[view]
        m = q.mean(0)
        if AGE:  # 目じりより後ろのしわは、横の絵にしかはっきり写らないので残す
            dx, dy = xx - m[0], yy - m[1]
            eyes |= (dx > -u * 0.13) & (dx < u * 0.40) & (np.abs(dy) < u * 0.40)
            eyes |= (dx > -u * 0.17) & (dx < u * 0.40) & (np.abs(dy - u * 0.02) < u * 0.08)  # 目じりの端
            eyes |= (dx > -u * 0.52) & (dx < u * 0.40) & (dy > -u * 0.50) & (dy < -u * 0.16)  # 眉
        else:
            eyes |= (np.abs(xx - m[0]) < u * 0.40) & (np.abs(yy - m[1]) < u * 0.40)  # 横の目と眉は使わない
    return linear(im / 255), bad | eyes, feat, u


def fill(im, bad, s=6):
    """除いた所を、まわりの肌の色で埋める"""
    w, a = (~bad).astype(float), im * (~bad)[..., None]
    total, weight = np.zeros_like(im), np.zeros(bad.shape)
    for k in (s, s * 3, s * 9):
        b = blur(w, k)
        g = np.stack([blur(a[..., i], k) for i in range(3)], -1)
        need = np.clip(1 - weight, 0, 1)
        t = np.clip(b * 3, 0, 1) * need
        total += g / np.maximum(b, 1e-6)[..., None] * t[..., None]
        weight += t
    edge = blur(bad.astype(float), 1.6)[..., None] if EYES else 0.0  # 境目をぼかして、継ぎ目を見せない
    return np.where(bad[..., None], 1.0, np.clip(edge * 1.6, 0, 1)) * (total / np.maximum(weight, 1e-6)[..., None] - im) + im if EYES else np.where(bad[..., None], total / np.maximum(weight, 1e-6)[..., None], im)


def project(x, view):
    y = x @ Rotation.from_rotvec(H.pose[view][:3]).as_matrix().T + H.pose[view][3:]
    h, w = size[view]
    return np.stack([w / 2 + F * y[..., 0] / y[..., 1], h / 2 - F * y[..., 2] / y[..., 1]], -1), y


sample = lambda a, uv: ndimage.map_coordinates(a, [uv[..., 1], uv[..., 0]], order=1, mode="nearest")
size, photo, shade, coef = {}, {}, {}, {}
harmonics = lambda n: np.stack([np.ones(len(n)), n[:, 0], n[:, 1], n[:, 2], n[:, 0] * n[:, 1], n[:, 1] * n[:, 2], n[:, 0] * n[:, 2], 3 * n[:, 2] ** 2 - 1, n[:, 0] ** 2 - n[:, 1] ** 2], 1)
cloud, facing = dense(H.posed, H.tri, 0.0006, facing=True)
if ((cloud - H.posed.mean(0)) * facing).sum(1).mean() < 0:
    facing = -facing
for v in ("front", "side"):
    im, bad, feat, u = picture(v)
    size[v] = bad.shape
    # 光の当たり方を、面の向きだけで決まるなめらかな明るさ(2次の球面調和関数)で近似し、割り戻す
    uv, y = project(cloud, v)
    R = Rotation.from_rotvec(H.pose[v][:3]).as_matrix()
    see = ((facing @ R.T) * y).sum(1) < 0
    ij = uv[see].round().astype(int).clip(0, [size[v][1] - 1, size[v][0] - 1])
    order = np.argsort(-y[see, 1])
    nm = np.zeros((*size[v], 3))
    depth = np.full(size[v], 9.0)
    nm[ij[order, 1], ij[order, 0]] = facing[see][order]
    depth[ij[order, 1], ij[order, 0]] = y[see][order, 1]
    hole = ~ndimage.binary_closing(depth < 8, iterations=3)
    depth = np.where((depth > 8) & ~hole, ndimage.minimum_filter(depth, 5), depth)
    near = ndimage.distance_transform_edt(nm.any(-1) == 0, return_distances=False, return_indices=True)
    nm = nm[near[0], near[1]]
    nm = np.stack([blur(nm[..., i], 5) for i in range(3)], -1)
    nm /= np.maximum(np.linalg.norm(nm, axis=-1, keepdims=True), 1e-9)
    lum = im.mean(2)
    clean = ~bad & ~ndimage.binary_dilation(hole, iterations=3) & (feat["brow"] < 0.05) & ~ndimage.binary_dilation(feat["lip"], iterations=5) & (feat["lash"] < 0.05)
    A, b = harmonics(nm[clean]), lum[clean]
    w = np.ones(len(b))
    for _ in range(12):
        c = np.linalg.solve((A * w[:, None]).T @ A + np.eye(9) * len(b) * 1e-3 * np.r_[0, np.ones(8)], (A * w[:, None]).T @ b)
        w = 1 / np.maximum(1, np.abs(A @ c - b) / 0.03)
    light = np.maximum((harmonics(nm.reshape(-1, 3)) @ c).reshape(size[v]), 0.15 * np.median(b))
    light /= np.median(light[clean])
    coef[v] = c / np.median(A @ c)
    print(v, "光の強弱(5〜95%)", np.quantile(light[clean], [0.05, 0.95]).round(2), "肌として使う割合", clean.mean().round(3))
    flat = im / light[..., None] ** DELIGHT
    flat = flat / np.median(flat[clean], 0)
    if v == "front":  # 肌の色をそろえるときに見る範囲
        rows = np.arange(len(clean))[:, None]
        on = clean & (rows < np.quantile(z[v][:, 1], 0.995) - 25)  # あごより下は、首や襟が混ざるので除く
        Image.fromarray((ndimage.binary_erosion(on, iterations=4) * 255).astype("uint8")).save(out / "tone.png")
    # 影の濃い所は、割り戻すと色が偏るので信用しない
    trust = np.clip((light - 0.45) / 0.25, 0, 1)
    flat = np.minimum(flat, 2.0)
    if FINISH and v == "front":  # 下まぶた: 影を割り戻すと赤く濃くなるので、色みはまわりの肌に合わせ、明暗だけを弱く残す
        yy, xx = np.mgrid[: size[v][0], : size[v][1]]
        base = np.stack([blur(fill(flat, bad)[..., i], u * 0.30) for i in range(3)], -1)
        for q in (z[v][features.EYE[e]] for e in (-1, 1)):
            m, half = q.mean(0), np.ptp(q[:, 0]) / 2
            d = ((xx - m[0]) / (half * 1.45)) ** 2 + ((yy - m[1] - u * 0.13) / (u * 0.15)) ** 2
            k = np.clip((1.25 - d) / 0.5, 0, 1)[..., None] * (0.35 if AGE else 0.85)
            l0, l1 = fill(flat, bad).mean(2), base.mean(2)
            soft = base * (np.clip(l0 / np.maximum(l1, 1e-3), 0.6, 1.3) ** 0.55)[..., None]
            flat = flat * (1 - k) + soft * k
    # しわやくぼみの影は、面の向きだけでは消えない。目鼻と細かいむらを残し、中くらいの大きさの明暗を弱める
    keep = np.clip(blur(np.maximum.reduce([feat["brow"], feat["lash"], feat["lip"].astype(float)]), 3) * 3, 0, 1)
    g = np.log(np.maximum(fill(flat, bad | (keep > 0.3)).mean(2), 1e-3))
    flat = flat * np.exp(-MIDDLE * (blur(g, 2.5) - blur(g, u * 0.35)) * (1 - keep))[..., None]
    if BROAD:  # こけた頬のように広い影は、上の2つでは消えない。色みごと、まわりの肌に近づける
        g = np.log(np.maximum(fill(flat, bad | (keep > 0.3)), 1e-3))
        wide = np.stack([blur(g[..., i], u * 0.28) - blur(g[..., i], u * 1.1) for i in range(3)], -1)
        flat = flat * np.exp(-BROAD * wide * (1 - keep)[..., None])
    photo[v], shade[v] = (fill(flat, bad), ndimage.minimum_filter((~bad).astype(float), 3) * trust, depth), light
# 立体の特徴点と絵の特徴点のずれを、なめらかに広げておく。絵の色は、この分だけずらした所から取る
warp = {}
for v in ("front", "side"):
    warp[v] = np.zeros((*size[v], 2))
    if EYES:
        p, y = project(H.mark @ H.posed, v)
        up = H.mark @ nn
        see = H.ok & (((up @ Rotation.from_rotvec(H.pose[v][:3]).as_matrix().T) * y).sum(1) < 0) & (z[v + "_sigma"] < 6)
        d = z[v][see] - p[see]
        small = np.stack(np.meshgrid(np.arange(0, size[v][1], 4), np.arange(0, size[v][0], 4)), -1).astype(float)
        got = RBFInterpolator(p[see], np.clip(d, -10, 10), neighbors=40, smoothing=2.0, kernel="linear")(small.reshape(-1, 2)).reshape(small.shape)
        far = ndimage.distance_transform_edt(~np.isin(np.arange(size[v][0] * size[v][1]).reshape(size[v]), (p[see][:, 1].round().astype(int).clip(0, size[v][0] - 1) * size[v][1] + p[see][:, 0].round().astype(int).clip(0, size[v][1] - 1))))
        for i in range(2):
            warp[v][..., i] = ndimage.zoom(got[..., i], (size[v][0] / got.shape[0], size[v][1] / got.shape[1]), order=1) * np.clip(1.6 - far / 40, 0, 1)
        eye = features.EYE[1][see] | features.EYE[-1][see] if v == "front" else np.ones(see.sum(), bool)
        print(v, "絵をずらす量px 全体/目", np.linalg.norm(d, axis=1).mean().round(2), np.linalg.norm(d[eye], axis=1).mean().round(2))
front_feat = features.read(ref / "hair/front.png", z["front"])[1]

# 表面の画像の1点ごとに、位置と向きを求めて、絵の色を取り出す
steps = np.ceil(np.ptp(H.uv, 1).max(1) * N * 1.3).astype(int).clip(2, 80)
acc = {k: np.zeros((N * N, 3)) for k in ("front", "side")}
wt = {k: np.zeros(N * N) for k in ("front", "side")}
high = np.zeros(N * N)
count, light_uv, gap_uv, feature_uv = np.zeros(N * N), np.zeros(N * N), np.zeros(N * N), np.zeros(N * N)
right = -1 if (Rotation.from_rotvec(H.pose["side"][:3]).as_matrix() @ [1, 0, 0])[1] > 0 else 1  # 横のカメラに向く側
# 生え際からの角度
a0 = np.arccos(np.clip((H.neutral - D["mid"]) @ D["pole"] / np.linalg.norm(H.neutral - D["mid"], axis=1), -1, 1))
p0 = np.arctan2((H.neutral - D["mid"]) @ D["e2"], (H.neutral - D["mid"]) @ D["e1"]) % (2 * np.pi)
pr = blur(D["pr"], (0.6, 1.5), mode=("nearest", "wrap"))
line = np.array([D["A"][: np.argmax(np.r_[pr[8:, j], 0] < 0.5) + 8][-1] for j in range(len(D["B"]))])
line = ndimage.gaussian_filter1d(ndimage.median_filter(line, 5, mode="wrap"), 1.5, mode="wrap")
line = D["line"] if "line" in D else line
gap = np.where(H.ears, -1.0, np.interp(p0, np.r_[D["B"], 2 * np.pi], np.r_[line, line[:1]]) - a0)
nose_uv, brow_uv = np.zeros(N * N), np.zeros(N * N)
if FINISH:  # 鼻の穴の奥の点。外側の肌に含まれない面のうち、鼻先の近くにあるもの
    from head import QUADS, SKIN
    from scipy.spatial import cKDTree

    tip = H.neutral[SKIN & (np.abs(H.neutral[:, 0]) < 0.006)]
    tip = tip[tip[:, 1].argmin()]
    inside = np.unique(QUADS[~SKIN[QUADS].all(1)])
    q = H.neutral[inside]
    inside = inside[(np.abs(q[:, 0]) < 0.022) & (np.abs(q[:, 2] - tip[2]) < 0.022) & (q[:, 1] < tip[1] + 0.035)]
    hole = cKDTree(H.neutral[inside])
    np.save(out / "nostril.npy", H.neutral[inside])
    print("鼻の穴の点", len(inside))
FOLD = bool(os.environ.get("FOLD")) and FINISH  # 正面の絵から、しわの筋も写す(fold.png)
if FOLD:
    sys.path.append(str(Path(__file__).resolve().parents[1] / "kinu"))
    import folds

    raw_im = linear(np.asarray(Image.open(art("front")).convert("RGB")) / 255.0)
    fold_im = folds.read(raw_im, front_feat, z["front"], "front", *P.regions(ref / "hair/front.png"))[0]
    fold_uv = np.zeros(N * N)
mark = np.maximum.reduce([front_feat["brow"], front_feat["lash"], blur(front_feat["lip"].astype(float), 1.5)])
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s, r = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - s) * (1 - r), s * (1 - r), s * r, (1 - s) * r], 1)
    sel = np.flatnonzero(steps == k)
    for part in np.array_split(sel, max(1, len(sel) * k * k // 3000000)):
        q = H.quads[part]
        x = np.einsum("sk,qkd->qsd", w, H.posed[q]).reshape(-1, 3)
        n = np.einsum("sk,qkd->qsd", w, nn[q]).reshape(-1, 3)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        at = np.einsum("sk,qkd->qsd", w, H.uv[part]).reshape(-1, 2)
        i = (at[:, 1] * N).astype(int).clip(0, N - 1) * N + (at[:, 0] * N).astype(int).clip(0, N - 1)
        np.add.at(count, i, 1)
        np.add.at(gap_uv, i, (gap[q] @ w.T).ravel())
        high += np.bincount(i, x[:, 2], N * N)
        for v in ("front", "side"):
            x1, n1 = x, n
            if v == "side":  # 横の絵は片側だけなので、反対側は左右を入れ替えて使う
                flip = np.where(x[:, :1] * right < 0, [[-1.0, 1, 1]], [[1.0, 1, 1]])
                x1, n1 = x * flip, n * flip
            uv, y = project(x1, v)
            c = -(n1 @ Rotation.from_rotvec(H.pose[v][:3]).as_matrix().T * y).sum(1) / np.linalg.norm(y, axis=1)
            im, good, depth = photo[v]
            ij = uv.round().astype(int).clip(0, [size[v][1] - 1, size[v][0] - 1])
            see = y[:, 1] < ndimage.minimum_filter(depth, 3)[ij[:, 1], ij[:, 0]] + 0.005
            uv = uv + np.stack([sample(warp[v][..., j], uv) for j in range(2)], 1)
            g = np.clip((c - 0.18) / 0.5, 0, 1) ** 2 * see * np.clip(sample(good, uv) * 1.2 - 0.2, 0, 1)
            if v == "side":  # 目・鼻・口は正面だけから取る
                g = g * np.clip((np.abs(x[:, 0]) - 0.030) / 0.02, 0, 1)
            col = np.stack([sample(im[..., j], uv) for j in range(3)], 1)
            for j in range(3):
                acc[v][:, j] += np.bincount(i, g * col[:, j], N * N)
            wt[v] += np.bincount(i, g, N * N)
            if v == "front":
                light_uv += np.bincount(i, harmonics(n1) @ coef[v], N * N)
                if FINISH:
                    near_nose = np.linalg.norm(x - tip, axis=1) < 0.03
                    if near_nose.any():
                        d = hole.query(x[near_nose], distance_upper_bound=0.004)[0]
                        nose_uv += np.bincount(i[near_nose], np.clip(1.15 - d / 0.0017, 0, 1), N * N)
                    brow_uv += np.bincount(i, sample(front_feat["brow"], uv) * see * (c > 0), N * N)
                feature_uv += np.bincount(i, sample(mark, uv) * see * (c > 0), N * N)
                if FOLD:  # 輪郭の縁では影と区別できないので、正面を向いた面だけを使う
                    ear = (H.ears[q] @ w.T).ravel() > 0.1
                    fold_uv += np.bincount(i, sample(fold_im, uv) * see * ~ear * np.clip((c - 0.35) / 0.25, 0, 1), N * N)
filled = count > 0
near = ndimage.distance_transform_edt(~filled.reshape(N, N), return_distances=False, return_indices=True)
grid = lambda a: (a / np.maximum(count, 1)).reshape(N, N)[near[0], near[1]]
W = {v: grid(wt[v]) for v in wt}
C = {v: np.stack([(acc[v][:, j] / np.maximum(wt[v], 1e-9)).reshape(N, N)[near[0], near[1]] for j in range(3)], -1) for v in acc}
G, L, feature = grid(gap_uv), grid(light_uv), np.clip(grid(feature_uv), 0, 1)
both = (W["front"] > 0.15) & (W["side"] > 0.15)
match = np.median(C["front"][both], 0) / np.median(C["side"][both], 0)
print("横の絵の色を正面に合わせる倍率", match.round(3))
C["side"] = C["side"] * match
f, s = W["front"] ** 2 * 6, W["side"] ** 2
S1 = (C["front"] * f[..., None] + C["side"] * s[..., None]) / np.maximum(f + s, 1e-9)[..., None]
sure = np.clip((np.maximum(W["front"], W["side"]) - 0.05) / 0.25, 0, 1)
chin = (H.mark @ H.posed)[H.ok, 2].min()  # あごより下は、影と着物の照り返しがあるので使わない
sure *= np.clip((grid(high) - chin - 0.004) / 0.012, 0, 1)
# 絵に写らない所は、顔の面のつながりに沿って、なめらかに広げた色で埋める
at = np.zeros((len(H.neutral), 2))
at[H.quads.ravel()] = H.uv.reshape(-1, 2)
ij = (at * N).astype(int).clip(0, N - 1)
wv = blur(sure, 6)[ij[:, 1], ij[:, 0]] ** 2
cv = np.stack([blur(S1[..., j] * sure, 12)[ij[:, 1], ij[:, 0]] / np.maximum(blur(sure, 12)[ij[:, 1], ij[:, 0]], 1e-6) for j in range(3)], 1)
n = len(H.neutral)
e = np.concatenate([H.quads[:, [0, 1]], H.quads[:, [1, 2]], H.quads[:, [2, 3]], H.quads[:, [3, 0]]])
M = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
M = ((M + M.T) > 0).astype(float)
lap = diags(np.asarray(M.sum(1)).ravel()) - M
wide = spsolve((lap + diags(wv * 4 + 1e-4)).tocsc(), cv * wv[:, None] * 4 + 1e-4)
back = np.zeros((N * N, 3))
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s2, r = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - s2) * (1 - r), s2 * (1 - r), s2 * r, (1 - s2) * r], 1)
    m = steps == k
    a = np.einsum("sk,qkd->qsd", w, H.uv[m]).reshape(-1, 2)
    i = (a[:, 1] * N).astype(int).clip(0, N - 1) * N + (a[:, 0] * N).astype(int).clip(0, N - 1)
    back[i] = np.einsum("sk,qkd->qsd", w, wide[H.quads[m]]).reshape(-1, 3)
back = back.reshape(N, N, 3)[near[0], near[1]]
S1 = S1 * sure[..., None] + back * (1 - sure[..., None])

old = linear(np.asarray(Image.open(paint / "skin.png").convert("RGB"))[::-1] / 255.0)
stain = (np.abs(old - CLAY).max(-1) > 0.05) & (G > -np.deg2rad(9))
rear = np.zeros(n)
rear[H.neutral[:, 1] > H.eye_y + 0.030] = 1
rear_uv = np.zeros(N * N)
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s2, r = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - s2) * (1 - r), s2 * (1 - r), s2 * r, (1 - s2) * r], 1)
    m = steps == k
    a = np.einsum("sk,qkd->qsd", w, H.uv[m]).reshape(-1, 2)
    i = (a[:, 1] * N).astype(int).clip(0, N - 1) * N + (a[:, 0] * N).astype(int).clip(0, N - 1)
    rear_uv[i] = (rear[H.quads[m]] @ w.T).ravel()
rear_uv = rear_uv.reshape(N, N)[near[0], near[1]] > 0.5
stain |= (np.abs(old - CLAY).max(-1) > 0.05) & rear_uv
old[ndimage.binary_dilation(stain, iterations=4) & ((G > -np.deg2rad(9)) | rear_uv)] = CLAY
S0 = old / CLAY  # 肌の色を1とした比

seen_face = filled.reshape(N, N) & (W["front"] > 0.45) & (feature < 0.05) & (G < -np.deg2rad(4))
tone = lambda a: np.median(a[seen_face], 0)
S1 = (S1 / tone(S1)) ** CONTRAST
made = {"S0": S0, "S1": S1}
if FINISH:
    dark = blur(np.clip(grid(nose_uv), 0, 1), 1.5)[..., None] * 0.92
    S1 = S1 * (1 - dark) + np.array([0.10, 0.055, 0.045]) * dark  # 鼻の穴の奥の色(肌を1とした比)
    # 眉を毛で作るための肌: 眉の絵を、まわりの肌の色に近づける。毛の下地として少しだけ残す
    b = np.clip(blur(grid(brow_uv), 5) * 2.2, 0, 1)
    plain = np.stack([blur(S1[..., j] * (1 - b), 45) / np.maximum(blur(1 - b, 45), 1e-3) for j in range(3)], -1)
    made = {"S1": S1, "S1hair": S1 * (1 - 0.55 * b[..., None]) + plain * 0.55 * b[..., None]}
if len(sys.argv) > 6:
    base = Image.open(sys.argv[6]).convert("RGB").resize((N, N), Image.BICUBIC)
    c0 = linear(np.asarray(base)[::-1] / 255.0)
    c0 = (c0 / tone(c0)) ** CONTRAST
    own = np.clip((np.abs(S0 - 1).max(-1) - 0.06) / 0.2, 0, 1)[..., None]  # 眉・唇・ほくろ・目元の影
    rim = np.clip((G + np.deg2rad(16)) / np.deg2rad(9), 0, 1)[..., None]  # 頭皮の色が額ににじむ所は、大まかな色を平らにする
    low = np.stack([blur(c0[..., j], 40) for j in range(3)], -1)
    c0 = c0 / np.where(rim > 0, np.maximum(low, 0.05) ** rim, 1)
    S2 = c0 * (1 - own) + S0 * own
    # CC0の肌の唇が、写した唇の外にはみ出す所は、まわりの肌の色で埋める
    red = (c0[..., 0] / np.maximum(c0[..., 1], 1e-3) > 1.45) & seen_face
    S2 = np.where(ndimage.binary_dilation(red, iterations=3)[..., None] & (own < 0.5), blur(np.where(red[..., None], 1.0, S2), (30, 30, 0)), S2)
    k = 30  # 約5mm
    keep = np.clip(blur(own[..., 0], 4) * 2 + feature, 0, 1)[..., None]
    soft = np.stack([blur(S1[..., j], k) for j in range(3)], -1)
    detail = np.log(np.maximum(c0, 1e-3))
    detail = detail - np.stack([blur(detail[..., j], k) for j in range(3)], -1)
    S3 = soft * np.exp(np.clip(detail, -0.5, 0.5)) * (1 - keep) + S1 * keep
    made.update(S2=S2, S3=S3)
x = np.clip((G + np.deg2rad(1.5)) / np.deg2rad(9), 0, 1)
x = (x * x * (3 - 2 * x) * 0.82)[..., None]
info = {}
use = seen_face & (L > 0.2)
for name, a in made.items():
    lum = np.log(np.maximum(a.mean(-1), 1e-3))
    A = np.stack([np.log(L[use]), np.ones(use.sum())], 1)
    lum1 = lum[use]
    w = np.ones(len(lum1))
    for _ in range(8):
        c = np.linalg.solve((A * w[:, None]).T @ A, (A * w[:, None]).T @ lum1)
        w = 1 / np.maximum(1, np.abs(A @ c - lum1) / 0.05)
    info[name] = {"left_light": round(float(c[0] / CONTRAST), 3), "median": (CLAY * np.median(a[seen_face], 0)).tolist()}
    col = CLAY * a * (1 - x) + HAIR * x
    Image.fromarray((np.clip(encode(col), 0, 1)[::-1] * 255).round().astype("uint8")).save(out / f"{name}.png")
raw = np.log(np.maximum(L[use], 1e-3))
if FOLD:
    Image.fromarray((np.clip(grid(fold_uv), 0, 1)[::-1] * 65535).round().astype("uint16")).save(out / "fold.png")
info["light_range"] = np.exp(np.quantile(raw, [0.05, 0.95])).round(2).tolist()
if FINISH:
    info["S0"] = info["S1"]
info["light"] = {v: c.tolist() for v, c in coef.items()}  # 光の当たり方の近似の係数
(out / "textures.json").write_text(json.dumps(info, indent=1))
np.savez_compressed(out / "smile.npz", posed=H.posed)
print(info)
