"""タブラ(高い右の太鼓と、低い左の太鼓の組)の音を合成する道具(#215)。録音ではなく、実物の音色をまねた近似。

右の太鼓は、皮の真ん中の黒い部分(シヤーヒー)のおかげで、音の高さがはっきりする。そこで、整数倍の倍音で作る。右の太鼓はドに合わせた。
使い方:
    from tabla import BOL, CLAP, WAVE, SA, reed
    t.add(BOL["ダー"], 0, 0.8)   # t は drums.Track
"""
import numpy as np

from tone import RATE

SA = 261.63  # 右の太鼓の高さ。中央のド
_rng = np.random.default_rng(215)


def _t(sec):
    return np.arange(int(RATE * sec)) / RATE


def _tap(n, sec, decay):
    x = np.zeros(n)
    k = int(RATE * sec)
    x[:k] = np.diff(_rng.standard_normal(k), prepend=0) * np.exp(-_t(sec)[:k] * decay)
    return x


def _right(parts, sec, tap):
    """parts は (何倍音か, 大きさ, 減り方)"""
    t = _t(sec)
    y = sum(a * np.sin(2 * np.pi * SA * k * t) * np.exp(-t * d) for k, a, d in parts)
    y = y * np.minimum(1, t / 0.001) + tap * _tap(len(t), 0.02, 250)
    return y / np.abs(y).max()


NA = _right([(1, 0.10, 14), (2, 0.8, 9), (3, 0.9, 10), (4, 0.4, 16), (5, 0.2, 20)], 0.7, 0.35)    # 縁を打つ。よく響き、明るい
TIN = _right([(1, 0.35, 5), (2, 0.7, 5), (3, 0.25, 8)], 0.9, 0.12)                                # やわらかく響く
TE = _right([(1.6, 0.4, 70), (2.7, 0.3, 90)], 0.12, 0.5)                                           # 真ん中を押さえて打つ。響かない


def _ge():
    t = _t(0.9)
    f = 78 + 22 * (1 - np.exp(-t * 9))  # 手首で皮を押し、音の高さが少し上がる
    y = np.sin(2 * np.pi * np.cumsum(f) / RATE) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / RATE)
    y = y * np.exp(-t * 5) * np.minimum(1, t / 0.003) + 0.08 * _tap(len(t), 0.02, 200)
    return y / np.abs(y).max()


GE = _ge()


def _mix(a, b, ga, gb):
    y = np.zeros(max(len(a), len(b)))
    y[:len(a)] += a * ga
    y[:len(b)] += b * gb
    return y


BOL = {"ナ": NA * 0.7, "ター": NA * 0.7, "ティン": TIN * 0.7, "テ": TE * 0.55, "ゲ": GE, "ダー": _mix(NA, GE, 0.7, 1.0), "ディン": _mix(TIN, GE, 0.7, 1.0)}
LOW = {"ゲ", "ダー", "ディン"}  # 左の低い太鼓が鳴るボル


def _clap():
    t = _t(0.18)
    y = np.zeros(len(t))
    for d in (0, 0.009, 0.019):  # 手のひらのずれで、短い音が重なる
        k = int(d * RATE)
        y[k:] += np.diff(_rng.standard_normal(len(t) - k), prepend=0) * np.exp(-t[:len(t) - k] * 45)
    return y / np.abs(y).max()


def _wave():
    t = _t(0.35)
    y = np.cumsum(_rng.standard_normal(len(t)))
    y = np.diff(y - np.convolve(y, np.ones(200) / 200, "same"), prepend=0) * np.sin(np.pi * t / 0.35) ** 2
    return y / np.abs(y).max()


CLAP, WAVE = _clap(), _wave()  # 手拍子と、手を振る所の目印(実際には音がしない)


def reed(f, sec):
    """ハルモニウム(小型のオルガン)をまねた、のびる音"""
    t = _t(sec)
    y = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 7)) + 0.5 * sum(np.sin(2 * np.pi * f * 1.004 * k * t) / k for k in range(1, 5))
    return y / np.abs(y).max() * np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.04)
