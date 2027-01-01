"""段階3-8(#217)で共通に使う、頭がそろった目印の音。"""
import numpy as np

from tone import RATE


def chime():
    """全部の頭がそろった目印。高いド・ミ・ソの、澄んだ鐘の音。ほかの音にはない、長くのびる音にする"""
    t = np.arange(int(RATE * 1.3)) / RATE
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d * k) for f, a in ((1046.5, 1), (1318.5, 0.8), (1568, 0.8)) for k, d in ((1, 3.2), (2.76, 4)))
    return y / np.abs(y).max() * np.minimum(1, t / 0.002)


CHIME = chime()
