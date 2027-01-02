"""尺八に似せた、息の音を含む持続音を合成する道具(#218)。録音ではない。

使い方:
    from shaku import blow, save
    x = blow(9, 3.0)                                   # ラ(中央のドから半音9つ上)を3秒
    x = blow(9, 3.0, bend=[(0, -80), (0.3, 0), (1, -60)], loud=[(0, 0.3), (0.4, 1), (1, 0.1)], yuri=25)
    save("out/a.wav", [(0.0, x), (3.5, y)])            # (始まりの秒, 音) を並べて、wav と mp3 を書き出す

bend は (音の中の位置 0〜1, 高さのずれ(セント))、loud は (位置, 音の強さ)、yuri は音の後半の高さの揺れの幅(セント)
"""
import subprocess

import numpy as np

from tone import RATE, _save

_rng = np.random.default_rng(218)


def blow(semi, sec, bend=((0, -35), (0.12, 0), (1, -15)), loud=((0, 0.5), (0.25, 1), (0.8, 0.7), (1, 0.15)), yuri=0.0):
    n = int(RATE * sec)
    t, p = np.arange(n) / RATE, np.linspace(0, 1, n)
    c = np.interp(p, *zip(*bend)) + yuri * np.sin(2 * np.pi * 4.6 * t) * np.clip((p - 0.4) / 0.3, 0, 1)
    f = 261.6256 * 2 ** ((semi + c / 100) / 12)
    ph, a = 2 * np.pi * np.cumsum(f) / RATE, np.interp(p, *zip(*loud))
    y = np.sin(ph) + 0.42 * a * np.sin(2 * ph) + 0.22 * a ** 2 * np.sin(3 * ph) + 0.07 * a ** 2 * np.sin(4 * ph)
    spec, fr = np.fft.rfft(_rng.standard_normal(n)), np.fft.rfftfreq(n, 1 / RATE)  # 息の音。1200Hz のあたりを中心に残す
    w = np.fft.irfft(spec * np.exp(-((np.log(np.maximum(fr, 1) / 1200)) ** 2) / 0.9), n)
    w /= np.abs(w).max()
    puff = 0.5 * np.exp(-t / 0.05)  # 吹き始めの息
    env = np.minimum(1, t / 0.04) * np.minimum(1, (sec - t) / 0.12)
    return (y * a + w * (0.16 * a + puff)) * env


def save(path, events, tail=0.6, gain=0.5, echo=0.25):
    end = max(s + len(x) / RATE for s, x in events) + tail + 0.9
    y = np.zeros(int(end * RATE))
    for s, x in events:
        i = int(s * RATE)
        y[i:i + len(x)] += x
    for d, g in ((0.11, echo), (0.23, echo * 0.6), (0.41, echo * 0.35)):  # 部屋の響きの代わり
        k = int(d * RATE)
        y[k:] += g * y[:-k]
    _save(path, y, gain)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-b:a", "192k", path[:-3] + "mp3"], check=True)
    return round(len(y) / RATE, 1)
