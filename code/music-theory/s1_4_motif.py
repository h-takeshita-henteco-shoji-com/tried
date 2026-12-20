"""段階1-4(#202)の作曲課題: モチーフの1音を微分音でずらして聴き比べる。

サ ＝ ド4(261.63Hz)とし、サ3 とパ3 のドローン(タンプーラの役目のまね)の上でモチーフ ド ソ ファ ミ レ ファ ミ ソ を鳴らす。1音0.6秒。
  案A: 平均律のまま
  案B: ミ(ガ)だけを 22シュルティの7番 5/4(386.3セント、平均律より約14セント低い)にずらす
  案C: ミ(ガ)だけを 22シュルティの8番 81/64(407.8セント、平均律より約8セント高い)にずらす
  案D: ヤマンに寄せる。ファをマ♯(22シュルティの11番 45/32、590.2セント)にし、ミは 5/4。音と音の間を0.12秒かけて滑らかにつなぐ(ミーンドのまね)
ほかの音(ド、レ、ソ)は、案B〜D では 22シュルティの 1、9/8、3/2 にする。

ex04-モチーフを微分音で: 案A → 案B → 案C → 案D、間に1秒の無音

使い方: python s1_4_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from motif import MOTIF
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
SA = 261.63
DUR = 0.6
ET = {"C4": 0, "D4": 200, "E4": 400, "F4": 500, "G4": 700}
JI = {"C4": 1, "D4": 9 / 8, "G4": 3 / 2}


def cents(c):
    return SA * 2 ** (c / 1200)


def freqs(case):
    out_ = []
    for n in MOTIF:
        if case == "A":
            out_.append(cents(ET[n]))
        elif n in JI:
            out_.append(SA * JI[n])
        elif n == "E4":
            out_.append(SA * (81 / 64 if case == "C" else 5 / 4))
        else:  # F4
            out_.append(SA * (45 / 32 if case == "D" else 4 / 3))
    return out_


def render(fs, glide):
    n_note = int(RATE * DUR)
    total = n_note * len(fs)
    f = np.repeat(fs, n_note).astype(float)
    if glide:
        g = int(RATE * 0.12)
        for i in range(1, len(fs)):
            a = i * n_note
            f[a - g // 2:a + g // 2] = np.linspace(fs[i - 1], fs[i], g)
    t = np.arange(total) / RATE
    ph = np.cumsum(f) / RATE
    y = np.zeros(total)
    for k in range(1, 7):
        y += 1.4 * np.sin(2 * np.pi * k * ph) / k ** 1.5
        for d in (SA / 2, SA * 3 / 4):
            y += 0.5 * np.sin(2 * np.pi * d * k * t) / k ** 1.5
    return y * np.clip(np.minimum(t / 0.05, (total / RATE - t) / 0.15), 0, 1)


gap = np.zeros(RATE)
parts = []
for case in "ABCD":
    parts += [render(freqs(case), glide=(case == "D")), gap]
y = np.concatenate(parts)
wav = f"{out}/ex04-モチーフを微分音で.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
