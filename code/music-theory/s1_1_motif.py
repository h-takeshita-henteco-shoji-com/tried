"""段階1-1(#196)の作曲課題: 共通のモチーフ(motif.py)を、倍音列の音だけで作り変える。

8〜12倍音は、基音の3オクターブ上のドから始まり、ド レ ミ (ファとファ♯の間) ソ にあたる。
  8倍 ド  9倍 レ(平均律より約4セント高い)  10倍 ミ(平均律より約14セント低い)
  11倍 ファとファ♯のほぼ中間(平均律のファより約51セント高い)  12倍 ソ(平均律より約2セント高い)
案A と案B は、元のモチーフと同じ高さ(ド4 から)で聴き比べるため、基音を ド1(32.70Hz)とした周波数で鳴らす。
案C は、ド1 では低すぎてスピーカーで鳴りにくいので、基音を ド2(65.41Hz)とし、1オクターブ上(ド5 から)で鳴らす。
元のモチーフ ド ソ ファ ミ レ ファ ミ ソ のうち、ファだけが倍音列にない。

ex07-モチーフを倍音列で: 次の4つを、間に0.8秒の無音を入れて順に鳴らす。1音0.45秒
  元   元のモチーフ(平均律)
  案A  ファを11倍音に置き換える。ほかの音も倍音の周波数にする: 8 12 11 10 9 11 10 12
  案B  トゥバでよく使う倍音(6 8 9 10 12。ソ3 ド4 レ4 ミ4 ソ4)だけで、形をまねる: 8 12 10 9 8 10 9 12
       (ソから3つ降りて、ジグザグに上ってソで終わる形を残す)
  案C  案B を、ド2 の低い音を鳴らしたまま倍音を強めて鳴らす(ex01 と同じ、倍音唱法のまね)

ex24-完成した案A: 学習者が完成に選んだ案A を、2回くり返して鳴らす

使い方: python s1_1_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import note

from motif import MOTIF
from tone import RATE, _note, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
F0 = 32.703  # ド1(案C では2倍の ド2 を基音にする)
DUR = 0.45
A = [8, 12, 11, 10, 9, 11, 10, 12]
B = [8, 12, 10, 9, 8, 10, 9, 12]


def melody(freqs):
    return np.concatenate([_note(f, DUR) for f in freqs])


def smooth(x, ms=30):
    w = int(RATE * ms / 1000)
    return np.convolve(x, np.ones(w) / w, mode="same")


def overtone(ks):
    """低いド2(F0 の2倍)を鳴らし続け、ks の倍音を順に強める(s1_1_overtone.py と同じ作り)。"""
    n = int(RATE * DUR * len(ks))
    idx = np.minimum((np.arange(n) / RATE / DUR).astype(int), len(ks) - 1)
    sel = np.array(ks)[idx]
    t = np.arange(n) / RATE
    y = np.zeros(n)
    for k in range(1, 17):
        y += (1 / k + 1.2 * smooth((sel == k).astype(float))) * np.sin(2 * np.pi * F0 * 2 * k * t)
    return y


def norm(x):
    i = np.arange(len(x))
    x = x / np.max(np.abs(x))
    return x * np.clip(np.minimum(i / (RATE * 0.02), (len(x) - i) / (RATE * 0.1)), 0, 1)


gap = np.zeros(int(RATE * 0.8))
parts = [melody([note.Note(n).pitch.frequency for n in MOTIF]),
         melody([F0 * k for k in A]),
         melody([F0 * k for k in B]),
         overtone(B)]
y = np.concatenate(sum([[norm(p), gap] for p in parts], []))
# 完成に選んだ案A を、2回くり返して鳴らす(#196 で学習者が選んだ)
done = norm(np.concatenate([parts[1], parts[1]]))
wav_done = f"{out}/ex24-完成した案A.wav"
print(_save(wav_done, done, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_done, "-b:a", "128k", wav_done[:-4] + ".mp3"], check=True)
wav = f"{out}/ex07-モチーフを倍音列で.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
