"""絵から、しわの筋を読み取る。まわりより暗く、細長くつながった所を、太さ別に調べる。"""

import numpy as np
from scipy import ndimage

import features


def read(im, feat, uv, view, back, hair):
    """im は0〜1の色(線形)、feat は features.read の結果、uv は特徴点。0〜1のしわの濃さと、使ってよい範囲を返す"""
    u = feat["unit"]
    lum = np.log(np.maximum(im.mean(2), 0.02))
    yy, xx = np.mgrid[: lum.shape[0], : lum.shape[1]]
    bad = ndimage.binary_dilation(hair, iterations=14) | back
    bad |= ndimage.binary_dilation(feat["brow"] > 0.15, iterations=3) | ndimage.binary_dilation(feat["lip"], iterations=2)
    if view == "front":
        for s in (-1, 1):  # 目の中と、まつげの線
            q = uv[features.EYE[s] & (np.abs(features.P[:, 2] - features.EZ) < 0.0065)]
            m, half = q.mean(0), np.ptp(q[:, 0]) / 2
            bad |= ((xx - m[0]) / (half * 0.60)) ** 2 + ((yy - m[1]) / (u * 0.095)) ** 2 < 1
        lip = uv[features.LIP]  # 鼻の穴
        c = lip.mean(0)
        box = (yy < lip[:, 1].min() - u * 0.02) & (yy > c[1] - u * 0.72) & (np.abs(xx - c[0]) < u * 0.30)
        bridge = (np.abs(xx - c[0]) < u * 0.20) & (yy < lip[:, 1].min() - u * 0.05) & (yy > uv[features.EYE[1]][:, 1].mean() - u * 0.06)
        bad |= bridge  # 鼻筋の横の影は、しわではない
        bad |= ndimage.binary_dilation(box & (lum < ndimage.median_filter(lum, int(u * 0.3) | 1) - 0.45), iterations=5)
    # 除く所をまわりの明るさで埋めてから、2階微分で谷を探す。縁を谷と取り違えないため
    w = (~bad).astype(float)
    base = ndimage.gaussian_filter(lum * w, 6) / np.maximum(ndimage.gaussian_filter(w, 6), 1e-3)
    flat = np.where(bad, base, lum)
    out = np.zeros_like(lum)
    for size, gain in ((1.3, 1.0), (2.2, 1.0), (3.6, 1.1), (6.0, 1.3)):
        g = lambda o: ndimage.gaussian_filter(flat, size, order=o) * size**2
        a, b, c = g((0, 2)), g((2, 0)), g((1, 1))
        mid, dif = (a + b) / 2, np.hypot((a - b) / 2, c)
        across, along = mid + dif, mid - dif
        line = np.maximum(across - np.maximum(np.abs(along), 0), 0)  # 点(ほくろ、毛穴)を除き、筋だけを残す
        # 同じ向きに続く筋ほど強くする
        turn = 0.5 * np.arctan2(2 * c, a - b)
        cs, sn = (ndimage.gaussian_filter(line * f(2 * turn), size * 2.5) for f in (np.cos, np.sin))
        steady = np.hypot(cs, sn) / np.maximum(ndimage.gaussian_filter(line, size * 2.5), 1e-6)
        out = np.maximum(out, line * np.clip((steady - 0.35) / 0.4, 0, 1) * gain)
    ok = ~ndimage.binary_dilation(bad, iterations=2)
    out = np.clip((out - 0.018) / 0.10, 0, 1) * ok
    return ndimage.gaussian_filter(out, 0.6), ok
