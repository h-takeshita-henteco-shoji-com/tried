"""帯の形を、締めた着物の断面の外周に張って求める。輪ゴムを掛けたときと同じく、へこみはまたぐ。"""

import os

import numpy as np

LOW, HIGH = (float(x) for x in os.environ.get("OBI_AT", "0.892,0.998").split(","))  # 帯の下と上の高さ(m)。男性の細い帯では変える
TURNS = 144
SOFT = 9.0  # 角を丸める幅(度)
ANGLE = np.arange(TURNS) / TURNS * 2 * np.pi
OUTWARD = np.stack([np.sin(ANGLE), np.cos(ANGLE)], 1)
ALONG = np.stack([np.cos(ANGLE), -np.sin(ANGLE)], 1)


def band(points, more=0.0012, rows=9):
    """points は袖を除いた着物の点(m)。高さごとに、各方向で最も出た点までの距離を求め、その外周を返す(段, 角度, 3)"""
    levels = np.linspace(LOW, HIGH, rows)
    mid = points[(points[:, 2] > LOW) & (points[:, 2] < HIGH), :2].mean(0)
    far = np.empty((rows, TURNS))
    for i, z in enumerate(levels):
        near = points[(points[:, 2] > max(LOW, z - 0.014)) & (points[:, 2] < min(HIGH, z + 0.014)), :2] - mid
        far[i] = (near @ OUTWARD.T).max(0)
    even = far.copy()
    for _ in range(3):  # 帯は縦に曲がりにくいので、上下の段をならす
        pad = np.vstack([even[:1], even, even[-1:]])
        even = np.maximum((pad[:-2] + 2 * pad[1:-1] + pad[2:]) / 4, far)
    # 帯は厚く硬いので、角を丸める。方向ごとの距離をなめらかにすると、外周はふくらんだ形のまま丸くなる
    step = np.minimum(np.arange(TURNS), TURNS - np.arange(TURNS)) * 360 / TURNS
    blur = np.exp(-0.5 * (step / SOFT) ** 2)
    soft = np.real(np.fft.ifft(np.fft.fft(even, axis=1) * np.fft.fft(blur / blur.sum()), axis=1))
    even = soft + np.percentile(even - soft, 97, axis=1)[:, None] + more
    slope = (np.roll(even, -1, 1) - np.roll(even, 1, 1)) / (2 * ANGLE[1])
    ring = even[..., None] * OUTWARD + slope[..., None] * ALONG + mid
    return np.concatenate([ring, np.broadcast_to(levels[:, None, None], (rows, TURNS, 1))], -1)


def gap(points, ring):
    """帯の内側から、最も外の布までのすき間(m)。角度5度ごと、各段で測る"""
    done = []
    for row in ring[1:-1]:
        mid, z = row[:, :2].mean(0), row[0, 2]
        q = points[abs(points[:, 2] - z) < 0.009][:, :2] - mid
        a, r = np.arctan2(q[:, 0], q[:, 1]), np.hypot(q[:, 0], q[:, 1])
        edge = row[:, :2] - mid
        order = np.argsort(np.arctan2(edge[:, 0], edge[:, 1]))
        ea, er = np.arctan2(edge[order, 0], edge[order, 1]), np.hypot(edge[order, 0], edge[order, 1])
        for t in np.deg2rad(np.arange(-180, 180, 5)):
            k = abs((a - t + np.pi) % (2 * np.pi) - np.pi) < np.deg2rad(4)
            if k.any():
                done.append(np.interp(t, ea, er, period=2 * np.pi) - r[k].max())
    return np.array(done)
