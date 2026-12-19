"""段階0-4(#195): クオンタイズ(音を拍の格子にぴったり合わせること)と、人が演奏したような揺れを聴き比べる。

#191 で完成にしたリズムのモチーフ(ex17)に、簡単なドラムを付けて、2回くり返す。速さは1分に100拍。
ドラム: キック(大太鼓)は1拍目と3拍目、スネア(小太鼓)は2拍目と4拍目、ハイハットは8分音符ごと。
ドラムの音は合成したもので、録音ではない。

ex02-a-クオンタイズ: すべての音を格子にぴったり置き、強さもすべて同じ
ex02-b-強さだけ変える: 位置は格子のまま。ハイハットは拍の頭を強く裏を弱く、メロディーの強さも少しずつ変える
ex02-c-強さと位置を変える: b に加えて、スネアを約15ミリ秒遅らせ、ハイハットとメロディーを数ミリ秒ずつ前後にずらす
揺れの量と向きはAIが決めた値で、特定の演奏者や曲を測ったものではない。ずれは乱数の種を固定して毎回同じにする。

使い方: python s0_4_groove.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import converter

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
SRC = "../../2026/11-29-AIと作曲するための音楽理論-03-段階0-2-音の長さと拍子記号を学ぶ/assets/ex17-休符を入れた案.musicxml"
BPM = 100
BEAT = 60 / BPM
BARS, LOOPS = 2, 2
MOTIF = [(n.offset, n.quarterLength, n.pitch.frequency) for n in converter.parse(SRC).flatten().notes]


def pluck(f, sec):
    t = np.arange(int(RATE * (sec + 0.3))) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k)) / k for k in range(1, 6))
    return y * np.minimum(1, t / 0.003) * np.minimum(1, np.maximum(0, (sec + 0.3 - t) / 0.05))


def kick():
    t = np.arange(int(RATE * 0.4)) / RATE
    f = 50 + 100 * np.exp(-t * 30)  # 高い音からすぐ下がる低い音
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 9)


rng_noise = np.random.default_rng(0)


def snare():
    t = np.arange(int(RATE * 0.25)) / RATE
    return (0.6 * rng_noise.standard_normal(len(t)) * np.exp(-t * 18) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25))


def hihat():
    n = int(RATE * 0.06)
    x = rng_noise.standard_normal(n)
    x = np.diff(np.diff(x, prepend=0), prepend=0)  # 差分を2回とって低い音を減らし、シャリッとした音にする
    return x / np.abs(x).max() * np.exp(-np.arange(n) / RATE * 60)


KICK, SNARE, HAT = kick(), snare(), hihat()


def render(name, accent, shift):
    rng = np.random.default_rng(1)
    total = BARS * 4 * LOOPS
    y = np.zeros(int((total * BEAT + 1.0) * RATE))

    def add(x, beat, gain, ms=0.0):
        j = max(0, int((beat * BEAT + ms / 1000) * RATE))
        y[j:j + len(x)] += gain * x[:len(y) - j]

    for loop in range(LOOPS):
        base = loop * BARS * 4
        for b in range(BARS * 4):
            add(KICK, base + b, 0.9) if b % 2 == 0 else add(SNARE, base + b, 0.5, 15 if shift else 0)
        for e in range(BARS * 8):
            g = (0.32 if e % 2 == 0 else 0.16) if accent else 0.24
            add(HAT, base + e / 2, g, rng.normal(0, 6) if shift else 0)
        for off, ql, f in MOTIF:
            g = rng.uniform(0.8, 1.15) * 0.45 if accent else 0.45
            add(pluck(f, ql * BEAT), base + off, g, rng.normal(0, 8) if shift else 0)
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)


render("ex02-a-クオンタイズ", accent=False, shift=False)
render("ex02-b-強さだけ変える", accent=True, shift=False)
render("ex02-c-強さと位置を変える", accent=True, shift=True)
