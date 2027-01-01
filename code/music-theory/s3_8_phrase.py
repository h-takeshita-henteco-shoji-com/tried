"""段階3-8(#217): 3拍でひと回りするメロディー(4分の3拍子)と、ドラム(4分の4拍子)のポリメーター。

「Kashmir」と同じ重ね方だが、メロディーは、この回のために作った別のもの。曲の音の並びとリズムは写していない。
ex07-メロディーとドラムの音: メロディーだけ(12拍) → ドラムだけ(12拍) → 同時に(36拍)。四分音符 = 80
メトロノームを、全部の拍で、同じ音で鳴らす(3拍と4拍の、どちらの頭も強めない)。ハイハットは、メトロノームと重なるので入れない
メロディー: レ レレ | ファ ミ♭ | レ。3拍で1回。音は、はじいた弦に似せた単純な音
頭がそろう所で、鐘の和音(s3_8_all_sounds.CHIME)を鳴らす
使い方: python s3_8_phrase.py <出力フォルダ>
"""
import sys

import numpy as np

from drums import KICK, SNARE, Track, hz, pluck
from s3_8_all_sounds import CHIME
from tone import RATE

out = sys.argv[1] if len(sys.argv) > 1 else "out"
PHRASE = [(0, 2, 0.5), (0.5, 2, 0.25), (0.75, 2, 0.25), (1, 5, 0.5), (1.5, 3, 0.5), (2, 2, 1)]  # 位置(拍)、中央のドから半音、長さ
t = Track(80)


def melody(at, n):
    for c in range(n):
        for p, s, d in PHRASE:
            t.add(pluck(hz(s), d * t.beat * 0.9), at + c * 3 + p, 0.75 if p == 0 else 0.5)


def drums(at, n):
    for c in range(n):
        for p in (0, 2):
            t.add(KICK, at + c * 4 + p, 1.0 if p == 0 else 0.75)
        for p in (1, 3):
            t.add(SNARE, at + c * 4 + p, 0.6)


_t = np.arange(int(RATE * 0.05)) / RATE
CLICK = np.sin(2 * np.pi * 1600 * _t) * np.exp(-_t * 90)  # メトロノーム。どの拍も同じ高さ、同じ大きさ
for a, n in ((0, 12), (13, 12), (26, 37)):
    for k in range(n):
        t.add(CLICK, a + k, 0.45)

for b in (26, 38, 50, 62):  # 3拍と4拍の頭がそろう所
    t.add(CHIME, b, 0.45)
melody(0, 4), drums(13, 3), melody(26, 12), drums(26, 9)
t.add(pluck(hz(2), 1.5), 62, 0.75), t.add(KICK, 62, 1.0)
print([round(x * t.beat, 1) for x in (0, 13, 26, 35, 38, 50, 62)])
t.save(f"{out}/ex07-メロディーとドラムの音.wav")
