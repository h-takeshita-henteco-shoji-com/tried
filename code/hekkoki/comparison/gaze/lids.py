"""まぶたの皮膚を、眼球の面に沿って鼻のほうへ滑らせる。体・まつげ・まぶたの線・涙の線に同じ式を使う。"""

import os

import numpy as np

CENTER = {1: np.array([0.0273, -0.0887, 1.4177]), -1: np.array([-0.0272, -0.0889, 1.4176])}  # 左目(着る人から見て)が1
RADIUS = 0.01304
if os.environ.get("EYES_AT"):  # さよ以外の人物の眼球の中心。左目、右目の順に x,y,z,x,y,z(m)
    _c = np.array([float(x) for x in os.environ["EYES_AT"].split(",")])
    CENTER = {1: _c[:3], -1: _c[3:]}
# 眼球の中心から見た、鼻のほうへの角度(度)と、滑らせる角度(度)
AT = np.array([-80.0, -50.0, 0.0, 38.0, 58.0, 85.0])
MOVE = np.array([0.0, 3.0, 5.0, 13.0, 9.0, 0.0])
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def slide(points, amount=1.0):
    p = np.array(points, float)
    for side, c in CENTER.items():
        q = p - c
        r = np.linalg.norm(q, axis=1)
        toward = -side * q[:, 0]  # 鼻のほうが正
        az = np.degrees(np.arctan2(toward, -q[:, 1]))
        el = np.degrees(np.arcsin(np.clip(q[:, 2] / np.maximum(r, 1e-9), -1, 1)))
        w = 1 - smooth((r - 0.0165) / 0.0135)  # 眼球から離れるほど動かさない
        w *= 1 - smooth((abs(el) - 24) / 36)
        w *= abs(az) < 100
        turn = np.radians(np.interp(az, AT, MOVE)) * w * amount
        flat = np.hypot(q[:, 0], q[:, 1])
        new = np.radians(az) + turn
        done = np.stack([-side * flat * np.sin(new), -flat * np.cos(new), q[:, 2]], 1) + c
        k = turn != 0
        p[k] = done[k]
    return p


FALL = 0.86  # 下を見たとき、上まぶたが下がる割合


def around(p):
    """近いほうの眼球の中心から見た位置。(左右の印, 差, 距離, 鼻のほうへの角度, 上下の角度)"""
    side = np.where(p[:, 0] > 0, 1, -1)
    q = p - np.where((side > 0)[:, None], CENTER[1], CENTER[-1])
    r = np.linalg.norm(q, axis=1)
    return side, q, r, np.degrees(np.arctan2(-side * q[:, 0], -q[:, 1])), np.degrees(np.arcsin(np.clip(q[:, 2] / np.maximum(r, 1e-9), -1, 1)))


def lower(points, turn=11.0, out=0.0009):
    """下まぶたを、眼球の面に沿って下げ、瞳のふくらみの分だけ前へ出す"""
    p = np.array(points, float)
    side, q, r, az, el = around(p)
    w = smooth((-el - 3) / 9) * (1 - smooth((-el - 26) / 34)) * (1 - smooth((abs(az) - 26) / 30)) * (1 - smooth((r - 0.0165) / 0.0135)) * (q[:, 1] < 0)
    a = np.radians(el - turn * w)
    flat = np.hypot(q[:, 0], q[:, 1])
    unit = np.stack([q[:, 0] / np.maximum(flat, 1e-9) * np.cos(a), q[:, 1] / np.maximum(flat, 1e-9) * np.cos(a), np.sin(a)], 1)
    done = p - q + unit * (r + out * w)[:, None]
    k = w > 0
    p[k] = done[k]
    return p


def down(points, partway, shut):
    """下を見たときの形。partway は FALL まで閉じた形、shut は閉じた形。上まぶたは閉じる途中、下まぶたは lower を使う"""
    p, half, end = (np.array(a, float) for a in (points, partway, shut))
    fall = (end - p)[:, 2]
    up = smooth(-fall / 0.0006)  # 閉じると下がる点が上まぶた
    side, q, r, _, _ = around(p)
    _, qe, re, _, _ = around(end)
    qh = half - (p - q)
    want = (1 - FALL) * r + FALL * re + 0.0004  # まっすぐ動かすと眼球に食い込むので、眼球からの距離を保つ
    near = (r < 0.022)[:, None]
    half = np.where(near, p - q + qh / np.maximum(np.linalg.norm(qh, axis=1), 1e-9)[:, None] * np.maximum(want, np.linalg.norm(qh, axis=1))[:, None], half)
    low = lower(p)
    return p + up[:, None] * (half - p) + (1 - up)[:, None] * (low - p)
