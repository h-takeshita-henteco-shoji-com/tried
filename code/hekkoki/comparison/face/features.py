"""画像から、眉・唇・黒目・ほくろの範囲を読み取る。特徴点で場所を決め、色で範囲を決める。"""

import numpy as np
from PIL import Image
from scipy import ndimage

from fit_head import MARK
from head import MEAN, g

P = MEAN[MARK]
PUPIL = MEAN[g.vertex_group_mask("pupils")]
EX, EZ = np.abs(PUPIL[:, 0]).mean(), PUPIL[:, 2].mean()
LIP = (g.vertex_group_mask("upper_lip") | g.vertex_group_mask("lower_lip"))[MARK]
FRONT = P[:, 1] < -0.05
EYE = {s: FRONT & (np.abs(P[:, 0] - s * EX) < 0.022) & (np.abs(P[:, 2] - EZ) < 0.011) for s in (-1, 1)}


def smooth(a, s):
    return np.stack([ndimage.gaussian_filter(a[..., i].astype(float), s) for i in range(3)], -1)


def read(path, uv, sides=(-1, 1), unit=None):
    """uv は729個の特徴点の画面での位置。sides は、見えている目の側(-1 は画面の左)。"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    h, w = im.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    if unit is None:
        unit = np.linalg.norm(uv[EYE[1]].mean(0) - uv[EYE[-1]].mean(0))
    lum = im.mean(2)
    out = {"unit": unit, "brow": np.zeros((h, w)), "lash": np.zeros((h, w)), "lip": np.zeros((h, w), bool), "iris": {}}
    # 眉: 目の上の帯の中で、まわりの肌より暗い所
    skin = ndimage.percentile_filter(ndimage.zoom(lum, 0.25, order=1), 75, size=int(unit * 0.55 / 4) | 1)
    skin = ndimage.zoom(skin, (h / skin.shape[0], w / skin.shape[1]), order=1)
    dark = np.clip((skin - lum - 16) / 55, 0, 1)
    for s in sides:
        c = uv[EYE[s]].mean(0)
        zone = (np.abs(xx - c[0]) < unit * 0.42) & (yy < c[1] - unit * 0.13) & (yy > c[1] - unit * 0.52)
        lab, n = ndimage.label(zone & (ndimage.gaussian_filter(dark, 1) > 0.25))
        if n:
            size = np.bincount(lab.ravel())
            size[0] = 0
            # 髪につながる塊は除く
            for i in range(1, n + 1):
                ys, xs = np.nonzero(lab == i)
                if ys.min() < c[1] - unit * 0.5 and np.ptp(ys) > unit * 0.3:
                    size[i] = 0
            if not size.any():
                continue
            keep = ndimage.binary_dilation(lab == size.argmax(), iterations=2)
            out["brow"] = np.maximum(out["brow"], np.where(keep, dark, 0))
        # まつげの際: まぶたの縁に沿った暗い線。目の下は涙袋の影と混ざるので薄くする
        band = (np.abs(xx - c[0]) < unit * 0.34) & (np.abs(yy - c[1]) < unit * 0.13)
        soft_dark = np.clip((skin - ndimage.gaussian_filter(lum, 0.6) - 45) / 55, 0, 1)
        out["lash"] = np.maximum(out["lash"], np.where(band, soft_dark * np.where(yy < c[1], 1.0, 0.45), 0))
        # 黒目: 白目にはさまれた暗い所の幅を、目の中ほどの行ごとに測る。まつげの行は幅が合わないので中央値で除く
        e = uv[EYE[s]]
        lo, hi = np.quantile(e[:, 0], [0.12, 0.88])
        soft = ndimage.gaussian_filter(lum, 0.8)
        runs = []
        for y in range(int(c[1] - unit * 0.05), int(c[1] + unit * 0.06)):
            if not 0 <= y < h:
                continue
            line = soft[y, max(int(lo), 0) : max(int(hi), 0) + 1]
            if len(line) < 6:
                continue
            cut = (np.quantile(line, 0.1) + np.quantile(line, 0.9)) / 2
            lab, n = ndimage.label(line < cut)
            if n:
                k = np.bincount(lab)[1:].argmax() + 1
                x = np.flatnonzero(lab == k)
                if x[0] > 0 and x[-1] < len(line) - 1:
                    runs.append((y, lo + x.mean(), len(x)))
        if len(runs) > 3:
            r = np.array(runs, float)
            good = np.abs(r[:, 2] - np.median(r[:, 2])) < 0.2 * np.median(r[:, 2])
            r = r[good]
            if len(r) < 3:
                continue
            cx, cy, rr = float(np.median(r[:, 1])), float(r[r[:, 2] >= np.quantile(r[:, 2], 0.7), 0].mean()), float(np.quantile(r[:, 2], 0.8) / 2)
            # 黒目の色をまつげの線と数えない。上まぶたの線が黒目に重なる所は残す
            out["lash"][((xx - cx) ** 2 + (yy - cy) ** 2 < (rr * 1.05) ** 2) & (yy > cy - rr * 0.45)] = 0
            out["iris"][s] = (float(np.median(r[:, 1])), float(r[r[:, 2] >= np.quantile(r[:, 2], 0.7), 0].mean()), float(np.quantile(r[:, 2], 0.8) / 2), float(np.quantile(e[:, 0], 0.98) - np.quantile(e[:, 0], 0.02)))
    # 唇: 口のまわりの帯の中で、肌より赤みが強いか暗い所
    m = uv[LIP]
    c, half = m.mean(0), np.ptp(m, 0) / 2
    zone = ((xx - c[0]) / (half[0] * 1.12)) ** 2 + ((yy - c[1]) / (half[1] * 1.45)) ** 2 < 1
    ring = (((xx - c[0]) / (half[0] * 1.6)) ** 2 + ((yy - c[1]) / (half[1] * 2.6)) ** 2 < 1) & ~(((xx - c[0]) / (half[0] * 1.3)) ** 2 + ((yy - c[1]) / (half[1] * 1.9)) ** 2 < 1)
    s = smooth(im, 1.2)
    red = s[..., 0] / (s[..., 1] + 1)
    base, spread = np.median(red[ring]), np.median(np.abs(red[ring] - np.median(red[ring])))
    a = zone & (red > base + max(0.05, 2.2 * spread))
    a |= zone & (lum < np.median(lum[ring]) * 0.62)
    a = ndimage.binary_opening(ndimage.binary_closing(a, iterations=3), iterations=2)
    lab, n = ndimage.label(a)
    if n:
        out["lip"] = ndimage.binary_fill_holes(lab == np.bincount(lab.ravel())[1:].argmax() + 1)
    return im, out


def eye_detail(im, uv, feat, sides=(-1, 1)):
    """目のまわりの細かい明暗(まわりとの比の対数)と、その範囲。眼球とまつげの線は除く。"""
    lum = im.mean(2) + 1
    h, w = lum.shape
    u = feat["unit"]
    yy, xx = np.mgrid[:h, :w]
    zone, eyes = np.zeros((h, w)), np.zeros((h, w), bool)
    for s in sides:
        e = EYE[s] & (np.abs(P[:, 2] - EZ) < 0.0065)
        q = uv[e]
        c = q.mean(0)
        half = np.ptp(q[:, 0]) / 2
        eyes |= ((xx - c[0]) / (half * 1.02)) ** 2 + ((yy - c[1]) / (u * 0.062)) ** 2 < 1
        d = np.maximum(np.abs(xx - c[0]) / (half * 1.25), np.where(yy < c[1], (c[1] - yy) / (u * 0.15), (yy - c[1]) / (u * 0.24)))
        zone = np.maximum(zone, np.clip((1 - d) / 0.15, 0, 1))
    ok = (~eyes & (feat["lash"] < 0.35) & (feat["brow"] < 0.1)).astype(float)
    blur = lambda a, s: ndimage.gaussian_filter(a, s)
    k = u * 0.085
    logs = np.log(blur(lum, u * 0.004))
    base = blur(logs * ok, k) / np.maximum(blur(ok, k), 1e-3)
    return np.where(ok > 0, logs - base, 0), zone * ok
