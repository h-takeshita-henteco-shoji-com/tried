"""python score.py 見本 描いたフォルダの親 出力.csv 見る向き... : 髪の範囲、毛の細かさ、流れ、生え際を見本と比べる。顔用の環境で実行する。"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import fit_photo as P

ref, root, out, views = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4:]
BOTTOM = {"front": 360, "side": 535, "oblique": 535}  # 着物と首の影を除く高さ(px)
light = lambda p: np.asarray(Image.open(p).convert("L"), float) / 255
BANDS = ((0.6, 1.2), (1.2, 2.4), (2.4, 4.8))
blur = ndimage.gaussian_filter


def fine(im, m):
    """髪の中の明暗のむら。細かさ3段階の標準偏差"""
    x = np.log(im + 0.03)
    w = np.maximum(blur(m.astype(float), 6), 1e-3)
    x = np.where(m, x, blur(x * m, 6) / w)
    return np.array([(blur(x, a) - blur(x, b))[m].std() for a, b in BANDS])


def flow(im, sigma=3.0):
    g = blur(np.log(im + 0.03), 0.8)
    x, y = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    xx, yy, xy = (blur(v, sigma) for v in (x * x, y * y, x * y))
    return 0.5 * np.arctan2(2 * xy, xx - yy), np.hypot(xx - yy, 2 * xy) / (xx + yy + 1e-9)


def hairline(im, m, back):
    """肌から髪へ明るさが変わる幅(mm)の中央値"""
    edge = m & ~ndimage.binary_erosion(m) & (ndimage.distance_transform_edt(~back) > 16)
    soft = blur(m.astype(float), 4)
    gy, gx = np.gradient(soft)
    y, x = np.nonzero(edge)
    n = np.stack([gy[y, x], gx[y, x]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    t = np.arange(-16, 17)
    line = ndimage.map_coordinates(blur(im, 0.7), [y[:, None] - n[:, :1] * t, x[:, None] - n[:, 1:] * t], order=1)
    rise = np.quantile(line, 0.95, axis=1) - np.quantile(line, 0.05, axis=1)
    slope = np.gradient(line, axis=1).max(1)
    ok = rise > 0.15
    return float(np.median(rise[ok] / slope[ok]) / P_F * 1000)


P_F = 2070
rows = []
for v in views:
    a = light(ref / "hair" / (v + ".png"))
    back, hair = P.regions(ref / "hair" / (v + ".png"))
    hair = ndimage.binary_opening(ndimage.binary_fill_holes(hair), iterations=3)
    hair[BOTTOM[v] :] = False
    edge0 = hairline(a, hair, back)
    ang0, coh0 = flow(a)
    for d in sorted(p for p in root.iterdir() if (p / (v + ".mask.png")).exists()):
        m = ndimage.binary_opening(light(d / (v + ".mask.png")) > 0.5, iterations=3)
        m[BOTTOM[v] :] = False
        b = light(d / (v + ".png"))
        both = ndimage.binary_erosion(hair & m, iterations=8)
        f0, f1 = fine(a, both), fine(b, both)
        ang, coh = flow(b)
        gap = np.abs((ang - ang0 + np.pi / 2) % np.pi - np.pi / 2)
        turn = float(np.rad2deg((gap * coh0)[both].sum() / coh0[both].sum()))
        edge1 = hairline(b, m, P.regions(d / (v + ".png"))[0])
        grain = float(np.abs(np.log(f1 / f0)).mean())
        rows.append({"method": d.name, "view": v, "iou": round(float((hair & m).sum() / (hair | m).sum()), 3), "grain": round(grain, 3), "bands": " ".join(f"{x:.2f}" for x in f1 / f0), "flow_deg": round(turn, 1), "edge_mm": round(edge1, 2), "edge_ref_mm": round(edge0, 2), "tone": round(float(b[both].mean() / a[both].mean()), 2), "look": round((grain + turn / 45 + abs(np.log(edge1 / edge0))) / 3, 3), "render_s": json.loads((d / "time.json").read_text())["render_seconds"].get(v)})
        print(rows[-1])
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
