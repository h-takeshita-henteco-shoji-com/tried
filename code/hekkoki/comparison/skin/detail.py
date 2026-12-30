"""python detail.py 見本 写した結果のフォルダ(paint) K 地図のフォルダ 出力先 : 二重の溝と、毛の眉を作る。GNM用。顔用の環境で実行する。

K は `C/skin/gnm`(tex3 と lashes.npz を使う)。height2.png は溝を足した高さの地図、S1c.png・S1hairc.png は溝の色を足した肌、brows.npz は眉の毛。
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import features
import fit_photo as P
import heads
from head import dense, normals

F, N = 2070, 4096
ref, paint, K, maps, out = (Path(a) for a in sys.argv[1:6])
out.mkdir(parents=True, exist_ok=True)
H = heads.load("gnm", paint)
v = H.neutral
blur = ndimage.gaussian_filter
rng = np.random.default_rng(21)

# 1. 二重の溝: 上まぶたの縁から少し上を、縁に沿って通る線
lash = np.load(K / "lashes.npz")
near = np.concatenate([lash[f"up{s}"][0] for s in (-1, 1)])
box = np.linalg.norm(v[H.quads].mean(1)[:, None] - v[near][None, ::4], axis=2).min(1) < 0.012
steps = 60
t = (np.arange(steps) + 0.5) / steps
a, b = [x.ravel() for x in np.meshgrid(t, t)]
w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 1)
pos = np.einsum("sk,qkd->qsd", w, v[H.quads[box]]).reshape(-1, 3)
at = np.einsum("sk,qkd->qsd", w, H.uv[box]).reshape(-1, 2)
row, col = (at[:, 1] * N).astype(int).clip(0, N - 1), (at[:, 0] * N).astype(int).clip(0, N - 1)
LID = P.person(ref).get("lid", 1.0)  # 二重の線の高さ。まぶたが下がった人物では小さくする
groove, total = np.zeros((N, N)), np.zeros((N, N))
value = np.zeros(len(pos))
for s in (-1, 1):
    rim = v[lash[f"up{s}"][0]]
    x = np.linspace(rim[0, 0], rim[-1, 0], 200)
    rim = np.stack([x] + [np.interp(x, rim[:, 0], rim[:, i]) for i in (1, 2)], 1)
    d, i = cKDTree(rim).query(pos)
    u = i / 199 if s > 0 else 1 - i / 199  # 0 が目がしら
    high = 0.0011 + LID * 0.0016 * np.sin(np.pi * np.clip(u * 0.80 + 0.06, 0, 1)) + 0.0004 * u
    strong = np.clip((u - 0.10) / 0.25, 0, 1) * np.clip((1.0 - u) / 0.08, 0.35, 1)  # 目がしら側は消えていく
    above = pos[:, 2] > rim[i, 2]
    value = np.maximum(value, above * (d < 0.006) * strong * np.exp(-(((d - high) / 0.00030) ** 2)))
np.add.at(groove, (row, col), value)
np.add.at(total, (row, col), 1)
groove = blur(groove / np.maximum(total, 1), 1.2)
HEIGHT = json.loads((maps / "surface.json").read_text())["height_mm"]
h = np.asarray(Image.open(maps / "height.png")).astype(float)[::-1] / 65535
h2 = np.clip(h - groove * 0.10 / HEIGHT, 0, 1)
Image.fromarray((h2[::-1] * 65535).round().astype("uint16")).save(out / "height2.png")
for name in ("S1", "S1hair"):
    im = np.asarray(Image.open(K / "tex3" / (name + ".png")).convert("RGB")).astype(float)[::-1]
    im = im * (1 - 0.12 * groove[..., None] * [0.85, 1.0, 1.05])
    Image.fromarray(im[::-1].round().clip(0, 255).astype("uint8")).save(K / "tex3" / (name + "c.png"))
print("溝の画素", int((groove > 0.5).sum()))

# 2. 眉: 見本の濃さの割合で根元を選び、筋の向きに沿って毛をのばす
z = np.load(ref / "landmarks.npz")
im, feat = features.read(ref / "hair/front.png", z["front"])
e = P.fit(P.observe(ref, ["front", "side"], 5), F, skull=0.008)["e"]
posed = v + np.tensordot(e, P.EXPR, 1)
pose = H.pose["front"]
R = Rotation.from_rotvec(pose[:3]).as_matrix()
height, width = im.shape[:2]


def project(x):
    y = x @ R.T + pose[3:]
    return np.stack([width / 2 + F * y[:, 0] / y[:, 1], height / 2 - F * y[:, 2] / y[:, 1]], 1), y


p, y = project(H.mark @ posed)
see = H.ok & (z["front_sigma"] < 6)
shift = RBFInterpolator(p[see], np.clip(z["front"][see] - p[see], -10, 10), neighbors=40, smoothing=2.0, kernel="linear")
cloud = dense(posed, H.tri, 0.0004)
cloud = cloud[(cloud[:, 1] < H.eye_y + 0.05) & (cloud[:, 2] > 0.27)]
uv, y = project(cloud)
front = np.full((height * 2, width * 2), 9.0)
ij = (uv * 2).round().astype(int).clip(0, [width * 2 - 1, height * 2 - 1])
np.minimum.at(front, (ij[:, 1], ij[:, 0]), y[:, 1])
ok = y[:, 1] < ndimage.minimum_filter(front, 5)[ij[:, 1], ij[:, 0]] + 0.003
cloud, uv = cloud[ok], uv[ok]
tree = cKDTree(uv + shift(uv))  # 絵の上での位置から、立体の点を引く
skin = cKDTree(posed)
nn = normals(v, H.tri)
lum = im.mean(2)
g = blur(lum, 0.6)
gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
xx, yy, xy = (blur(q, 1.8) for q in (gx * gx, gy * gy, gx * gy))
angle = 0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2
u = feat["unit"]
rows, hairs, ids = [], [], []
STEP, KN = 0.9, 11
for s in (-1, 1):
    c = z["front"][features.EYE[s]].mean(0)
    Y, X = np.mgrid[:height, :width]
    m = feat["brow"] * (np.abs(X - c[0]) < u * 0.5) * (Y < c[1])
    m = np.where(m > 0.12, m, 0) ** float(os.environ.get("BROWPOW", P.person(ref).get("browpow", 1.6)))
    xs = np.nonzero(m.sum(0) > 0.5)[0]
    head = (X - xs.min()) / np.ptp(xs)
    m = m * np.clip((head if s > 0 else 1 - head) / 0.22, 0.12, 1)  # 眉がしらは毛を減らす
    n = int(os.environ.get("BROWS", P.person(ref).get("brows", 750)))
    k = rng.choice(m.size, n, p=(m / m.sum()).ravel())
    q = np.stack([k % width, k // width], 1) + rng.uniform(-0.5, 0.5, (n, 2))
    along = (q[:, 0] - xs.min()) / np.ptp(xs)
    along = along if s > 0 else 1 - along  # 0 が眉がしら
    want = np.stack([s * (0.35 + 0.65 * np.clip(along * 1.6, 0, 1)), -(0.95 - 0.95 * np.clip(along * 1.35, 0, 1))], 1)  # 眉がしらは上へ、眉じりは外へ
    long = (0.0028 + 0.0026 * np.sin(np.pi * np.clip(along, 0, 1)) ** 0.7) * rng.uniform(0.75, 1.15, n) * (0.6 + 0.4 * np.clip(along / 0.3, 0, 1))
    px = long * F / y[:, 1].min() / (KN - 1)
    q = q - want / np.linalg.norm(want, axis=1, keepdims=True) * (px * 4 * np.clip(along / 0.3, 0.25, 1))[:, None]  # 濃い所が毛の中ほどに来るよう、根元を少し戻す
    path, d = [q], want / np.linalg.norm(want, axis=1, keepdims=True)
    for _ in range(KN - 1):
        a = ndimage.map_coordinates(np.cos(2 * angle), q[:, ::-1].T, order=1, mode="nearest"), ndimage.map_coordinates(np.sin(2 * angle), q[:, ::-1].T, order=1, mode="nearest")
        th = 0.5 * np.arctan2(a[1], a[0])
        f = np.stack([np.cos(th), np.sin(th)], 1)
        f *= np.sign((f * d).sum(1, keepdims=True) + 1e-9)
        d = d * 0.72 + f * 0.18 + want / np.linalg.norm(want, axis=1, keepdims=True) * 0.10
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        q = q + d * px[:, None]
        path.append(q)
    path = np.stack(path, 1)
    dist, i = tree.query(path.reshape(-1, 2), k=4)
    x = cloud[i].mean(1)
    dn, j = skin.query(x, k=3)
    wt = 1 / (dn + 1e-5)
    wt /= wt.sum(1, keepdims=True)
    back = ((v - posed)[j] * wt[..., None]).sum(1)
    up = (nn[j] * wt[..., None]).sum(1)
    up *= np.sign(((x - posed.mean(0)) * up).sum(1, keepdims=True))
    r = np.tile(np.linspace(0, 1, KN), n)
    lift = (0.00005 + 0.00055 * np.sin(np.pi * np.clip(r * 0.85, 0, 1)) * np.repeat(rng.uniform(0.3, 1.2, n), KN))
    line = (x + back + up * lift[:, None]).reshape(n, KN, 3)
    line = ndimage.gaussian_filter1d(line, 0.8, axis=1, mode="nearest")
    hairs.append(line)
    ids.append(cKDTree(v).query(line[:, 0])[1])
    print("眉", s, n, "本 長さmm", (np.linalg.norm(np.diff(line, axis=1), axis=2).sum(1).mean() * 1000).round(1), "絵とのずれpx", dist.mean().round(2))
np.savez(out / "brows.npz", line=np.concatenate(hairs), ids=np.concatenate(ids))
