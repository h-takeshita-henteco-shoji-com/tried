"""ドラムの音を合成する道具(#211)。s0_4_groove.py(#195)の音を、ほかの回からも使えるように分けたもの。録音ではない。

使い方:
    from drums import KICK, SNARE, HAT, CLAP, Track
    t = Track(bpm=120)
    t.add(KICK, 0, 0.9)      # 0拍目(曲の頭)に置く。位置は拍の数
    t.save("out/beat.wav")   # wav と mp3 を書き出す
"""
import subprocess

import numpy as np

from tone import RATE, _save

_rng = np.random.default_rng(0)


def _t(sec):
    return np.arange(int(RATE * sec)) / RATE


def _noise(n):
    x = _rng.standard_normal(n)
    x = np.diff(np.diff(x, prepend=0), prepend=0)  # 差分を2回とって低い音を減らす
    return x / np.abs(x).max()


def _kick():
    t = _t(0.4)
    return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / RATE) * np.exp(-t * 9)


def _snare():
    t = _t(0.25)
    return 0.6 * _rng.standard_normal(len(t)) * np.exp(-t * 18) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)


def _hat():
    t = _t(0.06)
    return _noise(len(t)) * np.exp(-t * 60)


KICK, SNARE, HAT = _kick(), _snare(), _hat()


def open_until(sec):
    """開いたハイハットを、sec 秒後に足で閉じて止めた音。閉じる瞬間の音は CLOSE_HAT を重ねる(#213)"""
    t = _t(sec)
    return _noise(len(t)) * np.exp(-t * 4) * np.minimum(1, (sec - t) / 0.006)


def _close_hat():
    """足で2枚を合わせて閉じたときの、短くつまった音"""
    t = _t(0.05)
    x = _rng.standard_normal(len(t))
    x = np.diff(x, prepend=0)  # 差分を1回にして、叩いた音より低い音を残す
    return x / np.abs(x).max() * np.exp(-t * 90)


CLOSE_HAT = _close_hat()


def pluck(f, sec):
    """弦をはじいたような音。旋律とベースに使う"""
    t = _t(sec + 0.2)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k)) / k for k in range(1, 6))
    return y * np.minimum(1, t / 0.003) * np.minimum(1, np.maximum(0, (sec + 0.2 - t) / 0.05))


def hz(semi):
    """中央のドから半音いくつか。12平均律"""
    return 261.63 * 2 ** (semi / 12)


class Track:
    def __init__(self, bpm):
        self.beat, self.ev = 60 / bpm, []

    def add(self, x, at, gain):
        self.ev.append((int(at * self.beat * RATE), x * gain))

    def save(self, wav, gain=0.5):
        y = np.zeros(max(i + len(x) for i, x in self.ev) + int(RATE * 0.3))
        for i, x in self.ev:
            y[i:i + len(x)] += x
        _save(wav, y, gain)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
        print(wav.split("/")[-1], round(len(y) / RATE, 1), "秒")
