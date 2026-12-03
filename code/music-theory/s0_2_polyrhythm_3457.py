"""段階0-2(#191): 同じ長さを 3つ・4つ・5つ・7つ に分ける4つの声部を、4種類の音色で重ねる。

ex09 (3つの拍子を重ねる) の続き。学習者の求めで、5 と 7 を足して 3+4+5+7 にした。
4つの声部はどれも1周期2.1秒で、その中を等しく分ける。周期の頭だけ4つの声部がそろう。
音色は倍音の足し方と減り方を変えて、数式で作った(本物の楽器の録音ではない)。

    3つ: ベース風(弦をはじく音)  ド(C3)   1音0.7秒
    4つ: マリンバ風(木を叩く音)    ソ(G4)   1音0.525秒
    5つ: クラリネット風(吹く音)    ミ(E5)   1音0.42秒
    7つ: ベル風(金属を叩く音)      ド(C6)   1音0.3秒
各声部の周期の頭の音を強く鳴らす。
ex10.wav: 3 → 3+4 → 3+4+5 → 3+4+5+7 → 7だけ → 5だけ → 4だけ → 3だけ
"""
import sys

import numpy as np
from music21 import note

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
CYCLE = 2.1


def hz(name):
    return note.Note(name).pitch.frequency


def bass(f, sec):  # 高い倍音ほど速く消える。弦をはじいた音に近い
    t = np.arange(int(RATE * sec)) / RATE
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 4 * k)) / k for k in range(1, 9))


def marimba(f, sec):  # 基音と4倍音。どちらもすぐ消える
    t = np.arange(int(RATE * sec)) / RATE
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)


def clarinet(f, sec):  # 奇数倍音だけ。吹いている間は音量が続く
    t = np.arange(int(RATE * sec * 0.8)) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7, 9))
    return y * np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.04) * 0.6


def bell(f, sec):  # 整数倍でない倍音を混ぜる。金属を叩いた音に近い
    t = np.arange(int(RATE * sec * 1.5)) / RATE
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 6), (2.76, 0.5, 10), (5.4, 0.25, 16)))


VOICES = {3: (bass, "C3", 1.0), 4: (marimba, "G4", 0.8), 5: (clarinet, "E5", 0.45), 7: (bell, "C6", 0.4)}


def add(y, start, x):
    x = x * np.minimum(1, np.arange(len(x)) / (RATE * 0.003))  # 立ち上がりのクリック音を消す
    i = int(start * RATE)
    y[i:i + len(x)] += x[:len(y) - i]


plan = [((3,), 2), ((3, 4), 2), ((3, 4, 5), 2), ((3, 4, 5, 7), 4), ((7,), 2), ((5,), 2), ((4,), 2), ((3,), 2)]
total = sum(n for _, n in plan) * CYCLE + len(plan) * 0.9 + 2
y, t = np.zeros(int(total * RATE)), 0.0
for layers, n in plan:
    for c in range(n):
        for k in layers:
            fn, name, vol = VOICES[k]
            unit = CYCLE / k
            for i in range(k):
                add(y, t + c * CYCLE + i * unit, fn(hz(name), unit) * vol * (1.0 if i == 0 else 0.45))
    t += n * CYCLE + 0.9
print(_save(f"{out}/ex10-3と4と5と7を重ねる.wav", y[:int((t + 1) * RATE)], 0.4))
