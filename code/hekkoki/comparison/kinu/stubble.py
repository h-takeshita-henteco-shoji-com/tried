"""python kinu/stubble.py 素材(age.py の出力) hair.json : 剃った頭頂部(月代)に、のび始めの短い毛を描き、肌のむらをおさえる。顔用の環境で実行する(#281)。

毛の範囲は、髪の縁(design.npz の line)から、hair.json の shaved(横の画像の点と、中央からの距離mm)まで。
肌の画像 S1.png、S1hair*.png に、うすい灰色と、根元から前へ向かう1〜2mmの線を重ねる。
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial.transform import Rotation

from head import QUADS, SKIN, g

X, mine = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
Image.MAX_IMAGE_PIXELS = None
D = np.load(X / "skin/gnm/design.npz")
F, N = 2070, 4096
mid, pole, e1, e2, B, line = (D[k] for k in ("mid", "pole", "e1", "e2", "B", "line"))
R, move, (w, h) = Rotation.from_rotvec(D["pose_side"][:3]).as_matrix(), D["pose_side"][3:], D["size_side"]
ahead = np.arctan2(-e2[1], -e1[1])
turn = lambda q: (q - ahead + np.pi) % (2 * np.pi) - np.pi
far = []
for half, u, v in mine["shaved"]:
    ray, base = np.array([(u - w / 2) / F, 1.0, -(v - h / 2) / F]) @ R, -move @ R
    q = base + ray * (half / 1000 - base[0]) / ray[0] - mid
    for k in (-1, 1):
        d = q * [k, 1, 1] / np.linalg.norm(q)
        far.append((turn(np.arctan2(d @ e2, d @ e1)), np.arccos(d @ pole)))
far = np.array(sorted(far))
# 頭の点の向きを、肌の画像の各画素へ写す
x = D["neutral"] - mid
q, uv = QUADS[SKIN[QUADS].all(1)], np.asarray(g.quad_uvs, float)[SKIN[QUADS].all(1)]
steps = np.ceil(np.ptp(uv, 1).max(1) * N * 1.4).astype(int).clip(2, 80)
V = np.zeros((N * N, 3))
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s, r = [a.ravel() for a in np.meshgrid(t, t)]
    c = np.stack([(1 - s) * (1 - r), s * (1 - r), s * r, (1 - s) * r], 1)
    m = steps == k
    at = np.einsum("sk,qkd->qsd", c, uv[m]).reshape(-1, 2)
    i = (at[:, 1] * N).astype(int).clip(0, N - 1) * N + (at[:, 0] * N).astype(int).clip(0, N - 1)
    V[i] = np.einsum("sk,qkd->qsd", c, x[q[m]]).reshape(-1, 3)
V = V.reshape(N, N, 3)
size = np.linalg.norm(V, axis=2)
hit = size > 1e-6
d = V / np.maximum(size, 1e-9)[..., None]
a, p = np.arccos(np.clip(d @ pole, -1, 1)), np.arctan2(d @ e2, d @ e1)
start = np.interp(p % (2 * np.pi), np.r_[B, 2 * np.pi], np.r_[line, line[:1]])
end = np.interp(turn(p), far[:, 0], far[:, 1], left=0, right=0)
ramp = lambda z, lo, hi: np.clip((z - lo) / (hi - lo), 0, 1)
rng = np.random.default_rng(281)
rough = ndimage.gaussian_filter(rng.standard_normal((N, N)), 9)
rough *= np.deg2rad(1.6) / rough.std()  # 縁を、まっすぐにしない
on = hit * ramp(a - start, -np.deg2rad(3), 0) * ramp(end + rough - a, 0, np.deg2rad(6))
on = ndimage.gaussian_filter(on, 2)
print("毛を描く画素", int((on > 0.5).sum()))
# 毛: 根元を散らし、まげから遠ざかる向き(画像の上での角度aの傾き)へ短い線を引く
gy, gx = np.gradient(ndimage.gaussian_filter(np.where(hit, a, 0), 3))
n = np.maximum(np.hypot(gx, gy), 1e-9)
y0, x0 = np.nonzero((rng.random((N, N)) < 0.0075) & (on > 0.05))
keep = rng.random(len(y0)) < on[y0, x0]
y0, x0 = y0[keep], x0[keep]
tilt = rng.normal(0, 0.5, len(y0))
cx, cy = gx[y0, x0] / n[y0, x0], gy[y0, x0] / n[y0, x0]
dx, dy = cx * np.cos(tilt) - cy * np.sin(tilt), cx * np.sin(tilt) + cy * np.cos(tilt)
long, dark = rng.uniform(12, 30, len(y0)), rng.uniform(0.45, 0.95, len(y0)) * np.where(rng.random(len(y0)) < 0.2, 0.3, 1)
ink = np.zeros((N, N))
for j in range(30):
    ok = j < long
    yy, xx = (y0 + dy * j).round().astype(int).clip(0, N - 1)[ok], (x0 + dx * j).round().astype(int).clip(0, N - 1)[ok]
    np.maximum.at(ink, (yy, xx), (dark * (1 - 0.5 * j / long))[ok])
ink = ndimage.gaussian_filter(ink, 1.0) * 2.4
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
encode = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - 0.055)
FINE, WIDE = mine.get("calm", (1, 1))  # 肌の細かいむらと、広い色の差を、どれだけ残すか
yy, xx = np.mgrid[:N, :N] / N
LIP = np.clip(1.6 - np.hypot((xx - 0.5) / 0.055, (yy - (1 - 0.530)) / 0.021), 0, 1)  # 唇の色は変えない。GNMの肌の画像では、唇の場所が決まっている


def calm(c):
    w = ndimage.gaussian_filter((c.mean(2) > 0.12).astype(float), 1.5) * (1 - LIP)  # 髪の下の暗い所は除く
    small = lambda z: z.reshape(N // 8, 8, N // 8, 8).mean((1, 3))  # 広いぼかしは、8分の1の大きさで計算する
    under = np.maximum(small(w), 0)

    def low(s):
        sum_ = np.maximum(ndimage.gaussian_filter(under, s / 8), 1e-3)
        return np.stack([ndimage.zoom(ndimage.gaussian_filter(small(np.log(c[..., i].clip(1e-3)) * w), s / 8) / sum_, 8, order=1) for i in range(3)], -1)

    near, far_ = low(40), low(420)
    log = far_ + (near - far_) * WIDE + (np.log(c.clip(1e-3)) - near) * FINE
    k = (np.clip(w * 2 - 1, 0, 1))[..., None]
    return np.exp(log) * k + c * (1 - k)


for tex in ("tex2", "tex3"):
    for f in sorted((X / "skin/gnm" / tex).glob("S1*.png")):
        im = np.asarray(Image.open(f))
        if im.ndim != 3 or im.shape[0] != N or im.dtype != np.uint8:
            print("飛ばす", f.name, im.shape)
            continue
        c = linear(im[::-1, :, :3] / 255.0)
        c = calm(c)
        grey = c.mean(2, keepdims=True) * np.array([0.98, 0.95, 0.95])
        c = c + (0.72 * (0.55 * c + 0.45 * grey) - c) * (on * 0.95)[..., None]
        c = c * (1 - ink.clip(0, 0.85)[..., None]) + np.array([0.03, 0.022, 0.02]) * ink.clip(0, 0.85)[..., None]
        Image.fromarray((np.clip(encode(c), 0, 1)[::-1] * 255).round().astype("uint8")).save(f)
        print(tex, f.name)
