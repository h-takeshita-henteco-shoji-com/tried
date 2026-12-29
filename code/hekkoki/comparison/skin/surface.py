"""python surface.py 見本 写した結果のフォルダ(paint) 肌の画像のフォルダ 出力先 : つやの地図と、毛穴の高さの地図を作る。GNM用。顔用の環境で実行する。

rough.png は粗さ(白いほどつやがない)、height.png は高さ(16ビット、灰色が0、1目盛り1/65535が HEIGHT mm)。
画像の座標に焼き付けるので、表情で面が動いても模様は肌の上を滑らない。
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

import features
import heads
from fit_head import MARK
from head import MEAN, dense

N, HEIGHT = 4096, 0.4
ref, paint, tex, out = (Path(a) for a in sys.argv[1:5])
out.mkdir(parents=True, exist_ok=True)
H = heads.load("gnm", paint)
steps = np.ceil(np.ptp(H.uv, 1).max(1) * N * 1.3).astype(int).clip(2, 80)
pos = np.zeros((N * N, 3), "f4")
have = np.zeros(N * N, bool)
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s, r = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - s) * (1 - r), s * (1 - r), s * r, (1 - s) * r], 1)
    m = np.flatnonzero(steps == k)
    for part in np.array_split(m, max(1, len(m) * k * k // 3000000)):
        at = np.einsum("sk,qkd->qsd", w, H.uv[part]).reshape(-1, 2)
        i = (at[:, 1] * N).astype(int).clip(0, N - 1) * N + (at[:, 0] * N).astype(int).clip(0, N - 1)
        pos[i] = np.einsum("sk,qkd->qsd", w, H.neutral[H.quads[part]]).reshape(-1, 3)
        have[i] = True
near = ndimage.distance_transform_edt(~have.reshape(N, N), return_distances=False, return_indices=True)
pos = pos.reshape(N, N, 3)[near[0], near[1]]
have = ndimage.binary_dilation(have.reshape(N, N), iterations=2)
texel = np.median(np.linalg.norm(np.diff(pos, axis=0), axis=-1)[have[1:]]) * 1000
mark = H.mark @ H.neutral
P = MEAN[MARK]
eye = {s: mark[features.EYE[s]].mean(0) for s in (-1, 1)}
lip = mark[features.LIP]
mouth = lip.mean(0)
unit = np.linalg.norm(eye[1] - eye[-1])
tip = mark[np.argmin(np.where(np.abs(P[:, 0]) < 0.006, P[:, 1], 9))]
print("1画素mm", texel.round(3), "目の間隔mm", (unit * 1000).round(1), "鼻先", tip.round(3))


def spot(c, size):
    """中心 c のまわりを、だ円の大きさ size(m)で1から0へなめらかに減らす"""
    c = H.neutral[H.skin][np.argmin(np.linalg.norm(H.neutral[H.skin] - np.asarray(c), axis=1))]  # 面の上の最も近い点に寄せる
    d = np.sqrt((((pos - np.asarray(c)) / np.asarray(size)) ** 2).sum(-1))
    return np.clip(1.25 - d, 0, 1) ** 2 * (3 - 2 * np.clip(1.25 - d, 0, 1))


level = (eye[1] + eye[-1]) / 2
front = np.clip((level[1] + 0.055 - pos[..., 1]) / 0.03, 0, 1)
nose = spot([0, tip[1] + 0.008, tip[2] + 0.004], [0.017, 0.022, 0.016])
bridge = spot([0, level[1] - 0.004, (level[2] + tip[2]) / 2], [0.010, 0.020, 0.026])
brow = spot([0, level[1] - 0.004, level[2] + 0.047], [0.036, 0.030, 0.022])
chin = spot([0, mouth[1] + 0.004, mouth[2] - 0.027], [0.016, 0.018, 0.011])
cheek = sum(spot([s * 0.044, level[1] + 0.012, (level[2] + mouth[2]) / 2 - 0.002], [0.024, 0.030, 0.026]) for s in (-1, 1))
lids = sum(spot(eye[s], [0.022, 0.020, 0.0125]) for s in (-1, 1))
# 唇は、肌の画像の赤みから範囲を決める
im = np.asarray(Image.open(tex / "S1.png").convert("RGB"))[::-1] / 255.0
lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
red = lin[..., 0] / np.maximum(lin[..., 1], 1e-3)
lips = ndimage.gaussian_filter(((red > np.median(red[(front > 0.9) & have]) * 1.18) & (np.linalg.norm((pos - mouth) / [0.032, 0.03, 0.015], axis=-1) < 1)).astype(float), 3)
rng = np.random.default_rng(11)
rough = 0.48 - 0.08 * np.maximum.reduce([nose, bridge * 0.8, brow * 0.8, chin * 0.6]) + 0.02 * cheek - 0.04 * lids
rough = rough * (1 - lips) + 0.36 * lips
# 毛穴: 顔の面に約1mm間隔で点を置き、点からの距離で小さなくぼみを作る
tri = H.tri[(H.neutral[H.tri][..., 1].mean(1) < level[1] + 0.07) & (H.neutral[H.tri][..., 2].mean(1) > 0.17)]
cloud = dense(H.neutral, tri, 0.00035)
cloud = cloud[rng.permutation(len(cloud))]
keep, tree_step = [], 0.00085
cell = np.floor(cloud / tree_step).astype(int)
_, first = np.unique(cell, axis=0, return_index=True)
seeds = cloud[first] + rng.normal(0, 0.00008, (len(first), 3))
want = have & (front > 0.02)
d, i = cKDTree(seeds).query(pos[want], k=2)
size = rng.uniform(0.00016, 0.00034, len(seeds))
deep = rng.uniform(0.3, 1.0, len(seeds))
pit = np.zeros((N, N))
pit[want] = -(deep[i[:, 0]] * np.exp(-((d[:, 0] / size[i[:, 0]]) ** 2)))
crease = np.zeros((N, N))  # 毛穴どうしの間の、ごく浅い溝
crease[want] = -np.exp(-(((d[:, 1] - d[:, 0]) / 0.00012) ** 2))
strength = front * (0.35 + 0.65 * np.clip(np.maximum.reduce([cheek, nose, bridge * 0.7, brow * 0.6, chin * 0.6]), 0, 1)) * (1 - 0.85 * np.clip(lids, 0, 1)) * (1 - lips)
# 絵から取った細かい凹凸: まわりより暗い所を、わずかに低くする
lum = np.log(np.maximum(lin.mean(-1), 1e-3))
detail = ndimage.gaussian_filter(lum, 0.8) - ndimage.gaussian_filter(lum, 5)
detail = np.clip(detail / 0.10, -1, 1)
dark = ndimage.gaussian_filter(((ndimage.gaussian_filter(lum, 1.5) - ndimage.gaussian_filter(lum, 60)) < -0.35).astype(float), 4)  # 眉・ほくろは凹凸にしない
detail *= front * (1 - np.clip(dark * 3, 0, 1)) * (1 - np.clip(lids, 0, 1))
wrinkle = lips * np.sin(pos[..., 0] / 0.00075 * 2 * np.pi + 6 * ndimage.gaussian_filter(rng.normal(0, 1, (N, N)), 25) * 25) * 0.5  # 唇の縦じわ
height = strength * (0.050 * pit + 0.010 * crease) + 0.014 * detail + 0.020 * wrinkle  # mm
height = np.where(have, height, 0)
Image.fromarray((np.clip(rough, 0, 1)[::-1] * 255).round().astype("uint8")).save(out / "rough.png")
Image.fromarray((np.clip(height / HEIGHT + 0.5, 0, 1)[::-1] * 65535).round().astype("uint16")).save(out / "height.png")
(out / "surface.json").write_text(json.dumps({"texel_mm": float(texel), "height_mm": HEIGHT, "pores": int(len(seeds)), "deepest_mm": float(-height.min()), "rough": {"nose": float(rough[nose > 0.9].mean()), "cheek": float(rough[cheek > 0.9].mean()), "lip": float(rough[lips > 0.9].mean())}}, indent=1))
print((out / "surface.json").read_text())
