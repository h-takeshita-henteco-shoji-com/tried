"""エウェの合奏で使う楽器の音を合成する道具(#216)。録音ではなく、実物の音色をまねた近似。

使い方:
    from ewe import BELL, BELL_LOW, RATTLE_D, RATTLE_U, KAGAN, FOOT, clave
    t.add(BELL, 2, 0.5)   # t は drums.Track
"""
import numpy as np

from tone import RATE

_rng = np.random.default_rng(216)


def _t(sec):
    return np.arange(int(RATE * sec)) / RATE


def _norm(y):
    return y / np.abs(y).max()


def _bell(f):
    """鉄のベル。整数倍でない倍音を重ね、硬い金属の音にする"""
    t = _t(0.45)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 11), (1.52, 0.5, 15), (2.74, 0.6, 20), (4.1, 0.35, 30), (5.6, 0.2, 45)))
    return _norm(y * np.minimum(1, t / 0.0006))


def _shake(sec, decay, attack):
    t = _t(sec)
    return _norm(np.diff(_rng.standard_normal(len(t)), prepend=0) * np.exp(-t * decay) * np.minimum(1, t / attack))


def _drum(f, decay, noise):
    """細い棒で叩く太鼓。高さが少し下がる"""
    t = _t(0.3)
    y = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.exp(-t * 60))) / RATE) * np.exp(-t * decay)
    return _norm(y + noise * _rng.standard_normal(len(t)) * np.exp(-t * 150))


BELL, BELL_LOW = _bell(830), _bell(560)
RATTLE_D, RATTLE_U = _shake(0.09, 45, 0.004), _shake(0.06, 70, 0.006)  # 下へ打つ音と、上の手に当てる音
KAGAN = _drum(430, 28, 0.5)   # 高い太鼓
FOOT = _drum(75, 12, 0.05)    # 足で踏む拍の代わりの、低い音
LOW2, HIGH3 = _drum(150, 14, 0.15), _drum(330, 18, 0.3)  # 3対2の見本用の、低い太鼓と高い太鼓


def clave():
    """堅い木の棒2本を打ち合わせる音"""
    t = _t(0.12)
    return _norm((np.sin(2 * np.pi * 2450 * t) + 0.3 * np.sin(2 * np.pi * 5100 * t)) * np.exp(-t * 55) * np.minimum(1, t / 0.0005))


CLAVE = clave()
