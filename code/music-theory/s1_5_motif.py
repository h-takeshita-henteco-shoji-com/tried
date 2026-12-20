"""段階1-5(#203)の作曲課題: モチーフをスレンドロで鳴らす。

モチーフ ド ソ ファ ミ レ ファ ミ ソ は、ド レ ミ ファ ソ の5つの音でできている。
低い順に、スレンドロの5つの音(5等分の型、0・240・480・720・960セント)に1つずつ置き換える:
  ド→1番目(0) レ→2番目(240) ミ→3番目(480) ファ→4番目(720) ソ→5番目(960)
ガムランらしく、金属の板のような音(整数倍でない倍音)で鳴らす。1音0.6秒。案は AI(Claude)が決めた。
  案A: スレンドロに置き換えたメロディーだけ
  案B: 案A を、2つ1組の楽器を 6Hz ずらした音(オンバ)で鳴らす(学習者が美しいと感じた 6Hz)
  案C: 案B に層を重ねる。4音ごとに低い銅鑼(1番目の音の2オクターブ下)を鳴らし、
       もう1つの楽器が、メロディーの音を2倍の速さで2回ずつ鳴らして飾る

ex04-スレンドロのモチーフ: 案A → 案B → 案C、間に1秒の無音

使い方: python s1_5_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from motif import MOTIF
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BASE = 293.66
SLENDRO = {"C4": 0, "D4": 240, "E4": 480, "F4": 720, "G4": 960}
DUR = 0.6
PARTIALS = [(1, 1.0), (2.76, 0.5), (5.40, 0.25)]


def strike(f, sec, detune=0.0, decay=1.2):
    t = np.arange(int(RATE * sec)) / RATE
    y = np.zeros_like(t)
    for ff in ([f - detune / 2, f + detune / 2] if detune else [f, f]):
        for r, a in PARTIALS:
            y += a * np.exp(-t * (decay + r * 0.6)) * np.sin(2 * np.pi * ff * r * t)
    return y * np.clip(t / 0.003, 0, 1)


def place(track, x, at):
    j = int(at * RATE)
    track[j:j + len(x)] += x[:max(0, len(track) - j)]


def piece(case):
    total = DUR * len(MOTIF) + 2.0
    y = np.zeros(int(RATE * total))
    for i, n in enumerate(MOTIF):
        f = BASE * 2 ** (SLENDRO[n] / 1200)
        place(y, strike(f, 2.0, detune=6.0 if case != "A" else 0.0), i * DUR)
        if case == "C":
            for k in range(2):  # 飾りの楽器: 1オクターブ上で2倍の速さ
                place(y, 0.45 * strike(f * 2, 0.6, decay=3.0), i * DUR + k * DUR / 2)
            if i % 4 == 3:  # 4音ごとに低い銅鑼
                place(y, 1.6 * strike(BASE / 4, 2.0, detune=3.0, decay=0.5), i * DUR + DUR)
    return y


parts = []
for case in "ABC":
    parts += [piece(case), np.zeros(RATE)]
y = np.concatenate(parts)
wav = f"{out}/ex04-スレンドロのモチーフ.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
