"""稲、草、ススキ、杉、広葉樹、赤松、竹の形を作る(#282)。単位は実寸(m)。land.py が並べる。"""

import numpy as np

from kit import Heap

unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
GREEN, LIME, GOLD, STRAW = np.array([0.060, 0.110, 0.016]), np.array([0.17, 0.22, 0.032]), np.array([0.43, 0.305, 0.072]), np.array([0.40, 0.31, 0.12])


def rice(rng, fine=True, tillers=16, spread=0.045, heap=None, at=(0, 0)):
    """実った稲の1株。穂が垂れる。fine は粒を1つずつ作る"""
    h = heap or Heap()
    for _ in range(tillers):
        q, r = rng.uniform(0, 2 * np.pi), spread * np.sqrt(rng.random())
        foot = np.array([at[0] + r * np.cos(q), at[1] + r * np.sin(q), 0.0])
        out = np.array([np.cos(q + rng.normal(0, 0.5)), np.sin(q + rng.normal(0, 0.5)), 0.0])
        side = np.array([-out[1], out[0], 0.0])
        tall, lean = rng.uniform(0.60, 0.72), rng.uniform(0.05, 0.28)
        t = np.linspace(0, 1, 5 if fine else 3)
        culm = foot + out * (lean * tall * t**2)[:, None] + np.array([0, 0, 1.0]) * (tall * t)[:, None]
        h.blade(culm, np.full(len(t), 0.0042 if fine else 0.007), side, LIME * 0.8, STRAW)
        n = 9 if fine else 5  # 穂: 弧を描いて垂れる
        s = np.linspace(0, 1, n)
        size, drop = rng.uniform(0.17, 0.23), rng.uniform(1.7, 2.6)
        ang = np.pi / 2 - 0.35 - drop * s**0.9
        arc = culm[-1] + np.cumsum(np.r_[[np.zeros(3)], (np.cos(ang)[:-1, None] * out + np.sin(ang)[:-1, None] * np.array([0, 0, 1.0])) * size / (n - 1)], 0)
        ripe = GOLD * rng.uniform(0.82, 1.15)
        if fine:
            h.blade(arc, np.full(n, 0.0016), side, STRAW)
            k = 88
            u = np.sort(rng.uniform(0.12, 1, k))
            p = np.stack([np.interp(u, s, arc[:, i]) for i in range(3)], 1)
            way = unit(np.stack([np.interp(np.minimum(u + 0.06, 1), s, arc[:, i]) - np.interp(np.maximum(u - 0.06, 0), s, arc[:, i]) for i in range(3)], 1))
            a = rng.uniform(0, 2 * np.pi, k)
            far = (0.0055 * np.sin(np.pi * np.clip(u, 0.1, 0.96)) + 0.0012) * np.sqrt(rng.random(k))
            p = p + (np.cos(a) * far)[:, None] * side + (np.sin(a) * far)[:, None] * np.cross(way, side) - np.array([0, 0, 0.006])
            d = unit(way + rng.normal(0, 0.16, (k, 3)) + [0, 0, -0.35])
            e1 = unit(np.cross(d, rng.normal(0, 1, (k, 3))))
            e2 = np.cross(d, e1)
            L, W = 0.0050, 0.0021
            v = np.stack([p - d * L, p + e1 * W, p + e2 * W, p - e1 * W, p - e2 * W, p + d * L], 1)
            f = np.array([[0, 2, 1, 1], [0, 3, 2, 2], [0, 4, 3, 3], [0, 1, 4, 4], [5, 1, 2, 2], [5, 2, 3, 3], [5, 3, 4, 4], [5, 4, 1, 1]])
            c = np.repeat((ripe * rng.uniform(0.8, 1.2, (k, 1)))[:, None], 6, 1)
            h.add(v, (f[None] + np.arange(k)[:, None, None] * 6).reshape(-1, 4), c.reshape(-1, 3))
        else:
            w = np.array([0.005, 0.015, 0.019, 0.017, 0.005])
            h.blade(arc, w, side, ripe * 0.95, ripe)
            h.blade(arc, w, unit(np.cross(side, unit(arc[-1] - arc[0]))), ripe * 0.95, ripe)
        for _ in range(rng.integers(3, 6) if fine else 3):  # 葉
            u = rng.uniform(0.25, 0.9)
            p = np.array([np.interp(u, t, culm[:, i]) for i in range(3)])
            q2 = q + rng.normal(0, 1.1)
            o2 = np.array([np.cos(q2), np.sin(q2), 0.0])
            s = np.linspace(0, 1, 7 if fine else 4)
            size, bend = rng.uniform(0.24, 0.40), rng.uniform(0.6, 2.0)
            ang = np.pi / 2 - 0.30 - bend * s**1.6
            line = p + np.cumsum(np.r_[[np.zeros(3)], (np.cos(ang)[:-1, None] * o2 + np.sin(ang)[:-1, None] * np.array([0, 0, 1.0])) * size / (len(s) - 1)], 0)
            old = rng.random() ** 1.6
            c0 = LIME * (1 - old) + STRAW * 0.9 * old
            h.blade(line, 0.0095 * np.sin(np.pi * np.clip(0.12 + 0.88 * s, 0, 1)) ** 0.6 * (1 if fine else 1.7) + 0.0008, np.array([-o2[1], o2[0], 0]), c0, c0 * 0.55 + STRAW * 0.45, fold=0.35 if fine else 0)
    return h


def paddy(rng, side=1.0):
    """遠くの田に敷く、約1m四方の稲"""
    h = Heap()
    for i in range(4):
        for j in range(4):
            rice(rng, False, 8, 0.07, h, ((i + 0.5) / 4 * side - side / 2 + rng.normal(0, 0.03), (j + 0.5) / 4 * side - side / 2 + rng.normal(0, 0.03)))
    return h


def tuft(rng, blades=26, tall=0.16, wide=0.07, dry=0.12, width=0.0045):
    """草の株"""
    h = Heap()
    for _ in range(blades):
        q, r = rng.uniform(0, 2 * np.pi), wide * np.sqrt(rng.random())
        o = np.array([np.cos(q + rng.normal(0, 0.7)), np.sin(q + rng.normal(0, 0.7)), 0])
        size, bend = tall * rng.uniform(0.45, 1.15), rng.uniform(0.3, 1.8)
        s = np.linspace(0, 1, 5)
        ang = np.pi / 2 - rng.uniform(0.0, 0.4) - bend * s**1.4
        line = np.array([r * np.cos(q), r * np.sin(q), -0.01]) + np.cumsum(np.r_[[np.zeros(3)], (np.cos(ang)[:-1, None] * o + np.sin(ang)[:-1, None] * np.array([0, 0, 1.0])) * size / 4], 0)
        c = STRAW * rng.uniform(0.6, 1.0) if rng.random() < dry else np.array([0.050, 0.095, 0.016]) * rng.uniform(0.7, 1.5) + np.array([0.03, 0.02, 0]) * rng.random()
        h.blade(line, width * np.array([0.9, 1, 0.8, 0.5, 0.08]) * rng.uniform(0.7, 1.3), np.array([-o[1], o[0], 0]), c * 0.75, c * 1.1)
    return h


def susuki(rng):
    """ススキの株。高さ約1.5m"""
    h = tuft(rng, 90, 1.15, 0.13, 0.25, 0.010)
    for _ in range(rng.integers(7, 12)):
        q = rng.uniform(0, 2 * np.pi)
        o = np.array([np.cos(q), np.sin(q), 0.0])
        tall, t = rng.uniform(1.25, 1.65), np.linspace(0, 1, 9)
        line = o * (0.06 + tall * rng.uniform(0.12, 0.35) * t**2.2)[:, None] + np.array([0, 0, 1.0]) * (tall * (t - 0.10 * t**4))[:, None]
        h.tube(line, np.linspace(0.003, 0.0012, 9), STRAW * 0.8, 4)
        for _ in range(22):  # 穂。片側へなびく
            u = rng.uniform(0.83, 1.0)
            p = np.array([np.interp(u, t, line[:, i]) for i in range(3)])
            d = unit(o * 0.55 + rng.normal(0, 0.10, 3) + [0, 0, rng.uniform(0.35, 1.0)])
            s = np.linspace(0, 1, 4)[:, None]
            side = unit(np.cross(d, rng.normal(0, 1, 3)))
            h.blade(p + d * s * rng.uniform(0.11, 0.19) + (o * 0.06 + [0, 0, -0.09]) * s**2, [0.002, 0.006, 0.006, 0.002], side, np.array([0.36, 0.27, 0.17]), np.array([0.52, 0.44, 0.33]))
    return h


def crown(h, rng, blobs, per, size, colours, droop=0.1):
    """葉のかたまり。blobs は (中心, 半径(左右), 半径(上下))。外側に多く付け、上ほど明るくする"""
    for c, a, b in blobs:
        n = int(per * a * a)
        d = unit(rng.normal(0, 1, (n, 3)))
        d[:, 2] = np.where(d[:, 2] < -0.45, -d[:, 2], d[:, 2])
        r = rng.uniform(0.62, 1.05, n) * (1 + 0.18 * np.sin(d[:, 0] * 5 + d[:, 2] * 4) * np.cos(d[:, 1] * 6))
        p = np.asarray(c) + d * r[:, None] * [a, a, b]
        up = unit(d * 0.8 + [0, 0, 0.7] + rng.normal(0, 0.45, (n, 3)))
        long = unit(np.cross(up, rng.normal(0, 1, (n, 3))) - [0, 0, droop])
        lit = np.clip(0.55 + 0.45 * d[:, 2] * 1.0 + 0.3 * (r - 0.85), 0.25, 1.15)
        col = np.asarray(colours)[rng.integers(0, len(colours), n)] * lit[:, None] * rng.uniform(0.8, 1.2, (n, 1))
        s = size * rng.uniform(0.7, 1.3, n)
        h.cards(p, long, np.cross(up, long), s, s * 0.62, col)


BARK = np.array([0.075, 0.058, 0.042])


def broad(rng, tall=10.0):
    """丸い広葉樹"""
    h = Heap()
    w = tall * rng.uniform(0.34, 0.44)
    h.tube([[0, 0, -0.3], [0.1, 0, tall * 0.2], [0.0, 0.1, tall * 0.42], [0.2, 0, tall * 0.7]], [tall * 0.030, tall * 0.022, tall * 0.017, tall * 0.006], BARK, 8)
    blobs = []
    for _ in range(30):
        d = unit(rng.normal(0, 1, 3))
        c = np.array([0, 0, tall * 0.52]) + d * [w * 0.70, w * 0.70, tall * 0.36] * rng.uniform(0.75, 1.1)
        blobs.append((c, w * rng.uniform(0.30, 0.48), w * rng.uniform(0.24, 0.36)))
        h.tube([[0.05, 0.05, tall * 0.38], (np.array([0, 0, tall * 0.42]) + c) / 2 + [0, 0, -0.2], c], [tall * 0.011, tall * 0.007, tall * 0.002], BARK, 5)
    tone = np.array([[0.042, 0.075, 0.018], [0.055, 0.092, 0.020], [0.075, 0.105, 0.024]]) * rng.uniform(0.85, 1.25)
    crown(h, rng, blobs, 260, 0.25, tone)
    return h


def bush(rng):
    """低い茂み。高さ約1.6m"""
    h = Heap()
    blobs = [(np.array([rng.normal(0, 0.6), rng.normal(0, 0.45), rng.uniform(0.35, 1.05)]), rng.uniform(0.40, 0.65), rng.uniform(0.35, 0.5)) for _ in range(9)]
    crown(h, rng, blobs, 900, 0.11, np.array([[0.045, 0.085, 0.020], [0.070, 0.105, 0.024], [0.085, 0.10, 0.030]]) * rng.uniform(0.8, 1.2))
    return h


def cedar(rng, tall=16.0):
    """杉。細い円すい"""
    h = Heap()
    h.tube([[0, 0, -0.3], [0, 0, tall * 0.5], [0, 0, tall]], [tall * 0.020, tall * 0.011, 0.02], np.array([0.085, 0.050, 0.035]), 8)
    low, w = tall * rng.uniform(0.04, 0.14), tall * rng.uniform(0.165, 0.21)
    n = 13000
    u = rng.random(n) ** 1.25
    q = rng.uniform(0, 2 * np.pi, n)
    z = low + (tall - low) * u
    r = w * (1 - u) ** 0.62 * (0.74 + 0.26 * np.cos(q * 6 + np.floor(u * 13) * 2.1)) * rng.uniform(0.55, 1.05, n) * (0.8 + 0.2 * np.sin(u * 50 + q))
    o = np.stack([np.cos(q), np.sin(q), 0 * q], 1)
    p = o * r[:, None] + np.stack([0 * z, 0 * z, z - 0.20 * r], 1)
    long = unit(o + rng.normal(0, 0.35, (n, 3)) + [0, 0, -0.35])
    across = unit(np.cross(long, rng.normal(0, 0.5, (n, 3)) + [0, 0, 1.0]))
    lit = np.clip(0.45 + 0.6 * r / (w * (1 - u) ** 0.62 + 0.1), 0.3, 1.1)[:, None]
    h.cards(p, long, across, rng.uniform(0.30, 0.62, n), rng.uniform(0.12, 0.22, n), np.array([0.026, 0.050, 0.016]) * lit * rng.uniform(0.75, 1.35, (n, 1)))
    return h


def pine(rng, tall=11.0):
    """赤松。曲がった幹と、平たい枝葉"""
    h = Heap()
    t = np.linspace(0, 1, 9)
    bend = np.stack([np.cumsum(rng.normal(0, 0.22, 9)), np.cumsum(rng.normal(0, 0.22, 9)), 0 * t], 1) * tall / 11
    bend -= bend[0]
    trunk = bend + np.array([0, 0, 1.0]) * (t * tall * 0.94 - 0.2)[:, None]
    h.tube(trunk, tall * np.linspace(0.021, 0.007, 9), np.array([0.19, 0.085, 0.045]), 8)
    blobs = []
    for _ in range(13):
        u = rng.uniform(0.48, 1.0)
        p = np.array([np.interp(u, t, trunk[:, i]) for i in range(3)])
        q = rng.uniform(0, 2 * np.pi)
        c = p + np.array([np.cos(q), np.sin(q), 0]) * tall * rng.uniform(0.05, 0.24) * (1.25 - u) * 1.6 + [0, 0, 0.35]
        h.tube([p, (p + c) / 2 + [0, 0, -0.1], c], [tall * 0.008, tall * 0.005, 0.01], np.array([0.15, 0.075, 0.045]), 5)
        blobs.append((c, tall * rng.uniform(0.07, 0.12), tall * 0.035))
    crown(h, rng, blobs, 760, 0.20, np.array([[0.030, 0.062, 0.022], [0.042, 0.078, 0.026]]), 0)
    return h


def bamboo(rng, tall=10.0):
    """竹の株。先がしなる"""
    h = Heap()
    for _ in range(18):
        q, r = rng.uniform(0, 2 * np.pi), 1.5 * np.sqrt(rng.random())
        o = np.array([np.cos(q), np.sin(q), 0.0])
        size, t = tall * rng.uniform(0.75, 1.1), np.linspace(0, 1, 10)
        line = o * r + o * (size * rng.uniform(0.12, 0.34) * t**2.6)[:, None] + np.array([0, 0, 1.0]) * (size * (t - 0.13 * t**5))[:, None]
        h.tube(line, np.linspace(0.045, 0.008, 10), np.array([0.13, 0.19, 0.045]), 6)
        n = 430
        u = rng.uniform(0.33, 1.0, n)
        p = np.stack([np.interp(u, t, line[:, i]) for i in range(3)], 1)
        away = unit(rng.normal(0, 1, (n, 3)) * [1, 1, 0.35])
        p = p + away * (rng.uniform(0.1, 0.95, n) * (1.15 - u) * 1.5)[:, None]
        long = unit(away + [0, 0, -0.8] + rng.normal(0, 0.3, (n, 3)))
        h.cards(p, long, unit(np.cross(long, rng.normal(0, 1, (n, 3)))), rng.uniform(0.22, 0.42, n), rng.uniform(0.07, 0.13, n), np.array([0.105, 0.150, 0.030]) * rng.uniform(0.6, 1.35, (n, 1)))
    return h
