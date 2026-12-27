"""python wind.py design.npz 形のフォルダ : ほつれ毛に前からの突風を当て、2秒(48コマ)の動きを計算する。顔用の環境で実行する。"""

import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

D = np.load(sys.argv[1])
folder = Path(sys.argv[2])
mid, pole, e1, e2, A, B = (D[k] for k in ("mid", "pole", "e1", "e2", "A", "B"))
table = np.concatenate([D["rs"], D["rs"][:, :1]], 1)
FRAMES, STEPS, GAP = 48, 12, 0.0006


def out_of_head(x):
    v = x - mid
    r = np.linalg.norm(v, axis=-1)
    u = v / r[..., None]
    a, p = np.arccos(np.clip(u @ pole, -1, 1)), np.arctan2(u @ e2, u @ e1) % (2 * np.pi)
    lim = ndimage.map_coordinates(table, [a / (A[1] - A[0]), p / (B[1] - B[0])], order=1, mode="nearest") + GAP
    return mid + u * np.maximum(r, lim)[..., None]


def gust(t):
    """0.4秒で吹き始め、1.2秒でおさまる風の強さ"""
    return np.clip((t - 0.3) / 0.15, 0, 1) * np.clip((1.4 - t) / 0.5, 0, 1)


def run(rest, seed):
    g = np.random.default_rng(seed)
    n, k = rest.shape[:2]
    x, old = rest.copy(), rest.copy()
    span = np.linalg.norm(np.diff(rest, axis=1), axis=2)
    stiff = 90.0 * (1 - 0.6 * np.linspace(0, 1, k))[None, :, None] * (0.02 / np.maximum(span.sum(1), 0.008))[:, None, None]
    dt = 1 / 24 / STEPS
    phase = g.uniform(0, 6.28, (n, 1, 1))
    frames = []
    for f in range(FRAMES):
        for i in range(STEPS):
            t = (f + i / STEPS) / 24
            wind = np.array([0.35, 1.0, 0.15]) * gust(t) * (1 + 0.45 * np.sin(2 * np.pi * 5.5 * t + phase + x[..., 2:3] * 40))
            force = (rest - x) * stiff * 14 + wind * 14.0
            new = x + (x - old) * 0.965 + force * dt * dt
            old = x
            x = new
            for _ in range(3):  # 毛の長さを保つ
                for j in range(1, k):
                    d = x[:, j] - x[:, j - 1]
                    x[:, j] = x[:, j - 1] + d * (span[:, j - 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
                x[:, :2] = rest[:, :2]
                x[:, 2:] = out_of_head(x[:, 2:])
        frames.append(x.copy())
    return np.array(frames)


def ribbons(c, width):
    t = np.gradient(c, axis=1)
    no = c - mid
    side = np.cross(t, no)
    side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-9)
    e = side * width[..., None] / 2
    dip = no / np.linalg.norm(no, axis=-1, keepdims=True) * width[..., None] * 0.10
    return np.stack([c - e - dip, c, c + e - dip], 2)


t0 = time.time()
x = run(np.load(folder / "hair.npz")["wisp"].astype(float), 1)
print("毛", x.shape, "計算 秒", round(time.time() - t0, 2), "先の動き 最大/中央mm", (np.linalg.norm(x[:, :, -1] - x[:1, :, -1], axis=2).max(0).max() * 1000).round(1), (np.median(np.linalg.norm(x[:, :, -1] - x[:1, :, -1], axis=2).max(0)) * 1000).round(1))
np.savez(folder / "wind-hair.npz", x=x.astype("f4"))
z = np.load(folder / "cards.npz")
x = run(z["line"].astype(float), 2)
np.savez(folder / "wind-cards.npz", x=np.array([ribbons(c, z["width"]) for c in x]).astype("f4"))
