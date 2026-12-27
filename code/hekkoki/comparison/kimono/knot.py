"""帯の結び目の形を作る。貝の口に似せた、平たい結び目。draw.py から使う。

帯を平たい板の列として扱う。結び目は、後ろの中心で帯をまたぐ「締め」と、左上へ出る「手」、右下へ折り返す「たれ」の3枚からなる。
座標は帯の後ろの中心を原点とし、横 u(着る人の左が正)、縦 w、体から離れる向き d(m)。時代考証はしていない。
"""

import numpy as np


def _strip(line, half, across, n=9):
    """中心線 line(点, 3) に沿って、幅 half*2 の帯を張る。across は点ごとの幅の向き"""
    s = np.linspace(-1, 1, n)
    p = line[:, None] + s[None, :, None] * half * across[:, None]
    p[..., 2] += 0.0016 * (1 - s[None] ** 2)  # 帯の真ん中を、わずかにふくらませる
    k = len(line)
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(k - 1) for j in range(n - 1)]
    return p.reshape(-1, 3), f


def _curve(points, n=40):
    """通る点から、なめらかな線を作る"""
    points = np.array(points, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    q = np.linspace(0, t[-1], n)
    p = np.stack([np.interp(q, t, points[:, i]) for i in range(3)], 1)
    for _ in range(12):  # 両端を留めて、折れ線の角を丸める
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p


def pieces(width=0.106):
    """(点, 面) の列。width は帯の幅"""
    half = width * 0.40
    turn = lambda deg: np.array([np.cos(np.deg2rad(deg)), np.sin(np.deg2rad(deg)), 0.0])
    out = []

    def add(line, deg, h=half):
        line = _curve(line)
        deg = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(np.atleast_1d(deg))), np.atleast_1d(deg)) if np.ndim(deg) else np.full(len(line), float(deg))
        out.append(_strip(line, h, np.array([turn(a) for a in deg])))

    # たれ: 締めの下から右下へ出て、折り返して戻る。二つ折りの輪になる
    add([(0.010, 0.006, 0.004), (-0.045, -0.026, 0.007), (-0.092, -0.054, 0.011), (-0.103, -0.060, 0.016), (-0.092, -0.053, 0.021), (-0.040, -0.022, 0.017), (0.012, 0.008, 0.012)], 120)
    # 手: 締めの下から左上へ出る。先は切りっぱなし
    add([(-0.012, -0.006, 0.008), (0.040, 0.026, 0.012), (0.075, 0.049, 0.012), (0.105, 0.069, 0.008)], 124)
    # 締め: 帯の下の縁から上の縁へ、結び目をまたぐ
    add([(-0.018, -width * 0.52, -0.006), (-0.016, -width * 0.46, 0.006), (-0.007, -0.022, 0.0185), (0.007, 0.022, 0.0195), (0.016, width * 0.46, 0.008), (0.018, width * 0.52, -0.006)], -14, half * 0.62)
    return out


def place(ring, cloth):
    """帯の輪 ring(段, 角度, 3) の後ろの中心に、結び目を合わせる。cloth は袖を除いた着物の点。どちらも腰がまっすぐ立った向きで渡す"""
    rows, turns = ring.shape[:2]
    back = ring[:, 0]  # 角度0が真後ろ
    mid = back[rows // 2]
    up = back[-1] - back[0]
    up /= np.linalg.norm(up)
    side = np.array([1.0, 0, 0])
    away = np.cross(up, side)
    away *= np.sign(away[1])
    # 腰の丸みに沿わせるため、横に離れるほど帯の面へ近づける
    reach = np.linspace(-0.13, 0.13, 53)
    row = ring[rows // 2]
    near = row[:, 1] > mid[1] - 0.08
    order = np.argsort(row[near, 0])
    fall = np.interp(reach, row[near, 0][order] - mid[0], ((row[near] - mid) @ away)[order])
    done = []
    c = (cloth - mid) @ np.stack([side, up, away], 1)
    c = c[(abs(c[:, 0]) < 0.16) & (abs(c[:, 1]) < 0.16) & (c[:, 2] > -0.09)]
    for p, f in pieces():
        d = p[:, 2] + 0.85 * np.interp(p[:, 0], reach, fall)
        # 着物に当たる所は、帯の幅ごとに5mm外へ逃がす
        over = np.where(((p[:, None, :2] - c[None, :, :2]) ** 2).sum(2) < 0.013**2, c[None, :, 2], -1).max(1) + 0.005 - d
        lift = np.maximum(over, 0).reshape(-1, 9).max(1)
        for _ in range(8):
            q = np.pad(lift, 1, "edge")
            lift = np.maximum(lift, (q[:-2] + 2 * q[1:-1] + q[2:]) / 4)
        d += np.repeat(lift, 9)
        done.append((mid + p[:, :1] * side + p[:, 1:2] * up + d[:, None] * away, f))
    return done
