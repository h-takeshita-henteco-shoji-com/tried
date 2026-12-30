"""python scalp.py design.npz 元のskin.png 出力.png : 肌の画像から古い生え際を消し、頭皮をうすく暗くする。顔用の環境で実行する。"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from head import QUADS, SKIN, g

D = np.load(sys.argv[1])
im = np.asarray(Image.open(sys.argv[2]).convert("RGB"))[::-1] / 255.0
N = len(im)
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
encode = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - 0.055)
im = linear(im)
CLAY, HAIR = np.array([0.68, 0.38, 0.234]), np.array([0.019, 0.011, 0.012])
A, B, mid = D["A"], D["B"], D["mid"]
pr = ndimage.gaussian_filter(D["pr"], (0.6, 1.5), mode=("nearest", "wrap"))
line = np.array([A[: np.argmax(np.r_[pr[8:, j], 0] < 0.5) + 8][-1] for j in range(len(B))])
line = ndimage.gaussian_filter1d(ndimage.median_filter(line, 5, mode="wrap"), 1.5, mode="wrap")
line = D["line"] if "line" in D else line  # 絵から細かく読んだ生え際があれば、それを使う
v = D["neutral"] - mid
u = v / np.linalg.norm(v, axis=1, keepdims=True)
a = np.arccos(np.clip(u @ D["pole"], -1, 1))
p = np.arctan2(u @ D["e2"], u @ D["e1"]) % (2 * np.pi)
gap = np.interp(p, np.r_[B, 2 * np.pi], np.r_[line, line[:1]]) - a  # 生え際より内側が正(ラジアン)
ears = g.vertex_group_mask("ears")
gap = np.where(ears, -1.0, gap)
eye = D["neutral"][g.vertex_group_mask("eyes"), 1].min()
rear = (D["neutral"][:, 1] > eye + 0.030).astype(float)  # 眉やまつげを消さないため、目より後ろだけで古い髪の色を探す
q = QUADS[SKIN[QUADS].all(1)]
uv = np.asarray(g.quad_uvs, float)[SKIN[QUADS].all(1)]
steps = np.ceil(np.ptp(uv, 1).max(1) * N * 1.4).astype(int).clip(2, 80)
G, W, H = np.full(N * N, -9.0), np.zeros(N * N), np.zeros(N * N)
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    s, r = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - s) * (1 - r), s * (1 - r), s * r, (1 - s) * r], 1)
    m = steps == k
    at = np.einsum("sk,qkd->qsd", w, uv[m]).reshape(-1, 2)
    i = (at[:, 1] * N).astype(int).clip(0, N - 1) * N + (at[:, 0] * N).astype(int).clip(0, N - 1)
    G[i] = (gap[q[m]] @ w.T).ravel()
    W[i] = (rear[q[m]] @ w.T).ravel()
near = ndimage.distance_transform_edt(G.reshape(N, N) < -8, return_distances=False, return_indices=True)
G, W = G.reshape(N, N)[near[0], near[1]], W.reshape(N, N)[near[0], near[1]]
stain = (np.abs(im - CLAY).max(-1) > 0.05) & ((W > 0.5) | (G > -np.deg2rad(9)))
stain = ndimage.binary_dilation(stain, iterations=4) & ((W > 0.5) | (G > -np.deg2rad(9)))
im[stain] = CLAY
x = np.clip((G + np.deg2rad(1.5)) / np.deg2rad(9), 0, 1)
x = (x * x * (3 - 2 * x) * 0.82)[..., None]
im = im * (1 - x) + HAIR * x
Image.fromarray((np.clip(encode(im), 0, 1)[::-1] * 255).round().astype("uint8")).save(sys.argv[3])
print("消した範囲", stain.mean().round(4))
