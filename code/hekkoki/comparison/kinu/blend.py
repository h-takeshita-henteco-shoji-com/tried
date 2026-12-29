"""python kinu/blend.py 見本のフォルダ しわを深くした3方向の絵.png : 目じりと下まぶただけを、しわを深くした絵に替えた肌用の絵 skin/{front,side}.png を作る。顔用の環境で実行する。

頭の形を合わせる絵(hair/)は変えない。色の違いは、大まかな明るさと色をそろえてから、縁をぼかして重ねる。
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import features

ref, sheet = Path(sys.argv[1]), Image.open(sys.argv[2]).convert("RGB").resize((1774, 887), Image.LANCZOS)
z = np.load(ref / "landmarks.npz")
(ref / "skin").mkdir(exist_ok=True)
SCALE = 144 / 134.9  # 見本を切り出したときの拡大率
blur = lambda a, s: np.stack([ndimage.gaussian_filter(a[..., i], s) for i in range(3)], -1)
for view, box, own in (("front", (4, 4, 588, 883), "front2"), ("side", (1186, 4, 1770, 883), "side")):
    old = np.asarray(Image.open(ref / f"hair/{view}.png").convert("RGB")).astype(float)
    new = sheet.crop(box)
    new = np.asarray(new.resize((round(new.width * SCALE), round(new.height * SCALE)), Image.LANCZOS)).astype(float)
    h, w = old.shape[:2]
    a, b = z[view], z[own]
    near = features.EYE[1] | features.EYE[-1]
    if view == "front":  # 正面は別の絵なので、目のまわりの特徴点で、大きさ・向き・位置をそろえる
        p, q = a[near, 0] + 1j * a[near, 1], b[near, 0] + 1j * b[near, 1]
        k = np.vdot(p - p.mean(), q - q.mean()) / np.vdot(p - p.mean(), p - p.mean())
        yy, xx = np.mgrid[:h, :w]
        at = (xx + 1j * yy - p.mean()) * k + q.mean()
        new = np.stack([ndimage.map_coordinates(new[..., i], [at.imag, at.real], order=3, mode="nearest") for i in range(3)], -1)
        print("正面の合わせ残りpx", np.abs((p - p.mean()) * k + q.mean() - q).mean().round(2))
    new = new[:h, :w] * blur(old, 16) / np.maximum(blur(new[:h, :w], 16), 1)
    yy, xx = np.mgrid[:h, :w]
    mask = np.zeros((h, w))
    for s in (-1, 1) if view == "front" else (-1,):
        c = a[features.EYE[s]].mean(0)
        x = (xx - c[0]) * (s if view == "front" else -1)  # こめかみの側が正
        y = yy - c[1]
        d = np.sqrt(((x - 34) / 46) ** 2 + ((y - 12) / 38) ** 2)  # 目じりと、その下
        low = np.sqrt((x / 40) ** 2 + ((y - 24) / 20) ** 2)  # 下まぶた
        mask = np.maximum(mask, np.clip((1.25 - np.minimum(d, low)) / 0.45, 0, 1))
    mask = ndimage.gaussian_filter(mask, 3)[..., None]
    done = old * (1 - mask) + new * mask
    Image.fromarray(done.round().clip(0, 255).astype("uint8")).save(ref / f"skin/{view}.png")
