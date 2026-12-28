"""python score_skin.py 見本 描いたフォルダ 肌の画像のフォルダ 出力.csv 見る向き... [gloss] : 肌の色、細かいむら、目鼻の見え方を見本と比べる。顔用の環境で実行する。"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import features
import fit_photo as P

ref, root, tex, out, views = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), [a for a in sys.argv[5:] if a != "gloss"]
GLOSS = "gloss" in sys.argv  # つやの強さも採点に加える
blur = ndimage.gaussian_filter
z = np.load(ref / "landmarks.npz")
info = json.loads((tex / "textures.json").read_text())
BANDS = ((0.6, 1.2), (1.2, 2.4), (2.4, 4.8))


def lab(im):
    c = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / [0.9505, 1.0, 1.089]
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def soft(a, m, s):
    """範囲の外の色を混ぜずにぼかす"""
    w = np.maximum(blur(m.astype(float), s), 1e-3)
    a = a if a.ndim == 3 else a[..., None]
    return np.stack([blur(a[..., i] * m, s) / w for i in range(a.shape[2])], -1).squeeze()


def flesh(path):
    back, hair = P.regions(path)
    im = np.asarray(Image.open(path).convert("RGB")) / 255.0
    r = ndimage.binary_opening((im[..., 0] > 0.32) & (im[..., 0] - im[..., 2] > 0.06), iterations=2)
    return im, ~back & ~ndimage.binary_dilation(hair, iterations=4) & r


rows = []
for v in views:
    a, ma = flesh(ref / "hair" / (v + ".png"))
    yy, xx = np.mgrid[: a.shape[0], : a.shape[1]]
    chin, brow = np.quantile(z[v][:, 1], 0.995), np.quantile(z[v][:, 1], 0.01)
    face = (yy < chin - 8) & (yy > brow - 45)
    detail = np.zeros(ma.shape, bool)  # 目・眉・唇のまわり。色とむらの採点からは除く
    pts = np.concatenate([z[v][features.EYE[s]] for s in (-1, 1)] + [z[v][features.LIP]])
    for x, y in pts.round().astype(int):
        if 0 <= y < ma.shape[0] and 0 <= x < ma.shape[1]:
            detail[y, x] = True
    detail = ndimage.binary_dilation(detail, iterations=13)
    for name in sorted(p.name for p in root.iterdir() if (p / (v + ".png")).exists()):
        b, mb = flesh(root / name / (v + ".png"))
        whole = ndimage.binary_erosion(ndimage.binary_fill_holes(ma & face) & ndimage.binary_fill_holes(mb & face), iterations=6)
        skin = whole & ma & mb & ~detail
        la, lb = lab(a), lab(b)
        shift = np.median(la[skin], 0) - np.median(lb[skin], 0)
        sa, sb = soft(la, skin, 9), soft(lb, skin, 9)
        de = float(np.linalg.norm(sa - sb, axis=-1)[skin].mean())
        ga, gb = (np.log(np.maximum(soft(im.mean(-1) + 0.02, whole, 0.5), 0.02)) for im in (a, b))
        band = lambda g: np.array([(blur(g, s) - blur(g, t))[ndimage.binary_erosion(skin, iterations=5)].std() for s, t in BANDS])
        ratio = band(gb) / band(ga)
        grain = float(np.abs(np.log(ratio)).mean())
        pa, pb = (blur(np.where(whole, g, soft(g, whole, 12)), 2) - blur(np.where(whole, g, soft(g, whole, 12)), 12) for g in (ga, gb))
        ncc = max(float(np.corrcoef(pa[whole], np.roll(pb, (i, j), (0, 1))[whole])[0, 1]) for i in range(-8, 9, 2) for j in range(-8, 9, 2))
        # つや: まわり(約6mm)より明るい所の強さ。細かいむらと分けるため、1mmほどぼかしてから測る
        inner = ndimage.binary_erosion(skin, iterations=4)
        shine = [np.quantile((blur(soft(im.mean(-1), whole, 0.5), 2) - soft(im.mean(-1), whole, 12))[inner], 0.97) for im in (a, b)]
        shiny = float(np.log(max(shine[1], 1e-4) / shine[0]))
        parts = [de / 10, grain, 1 - ncc] + ([abs(shiny)] if GLOSS else [])
        rows.append({"skin": name, "view": v, "colour_dE": round(de, 2), "tone_shift_dE": round(float(np.linalg.norm(shift)), 2), "grain": round(grain, 3), "bands": " ".join(f"{x:.2f}" for x in ratio), "features_corr": round(ncc, 3), "left_light": info.get(name, {}).get("left_light"), **({"gloss_ratio": round(float(np.exp(shiny)), 2)} if GLOSS else {}), "look": round(float(np.mean(parts)), 3)})
        print(rows[-1])
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
