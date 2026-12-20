"""段階1-3(#201)の作曲課題: 共通のモチーフを十二律の名前で書き直し、三分損益法と朱載堉の平均律で鳴らす。

黄鐘をド4(261.63Hz)と置く。モチーフ ド ソ ファ ミ レ ファ ミ ソ は、十二律では
  黄鐘 林鐘 仲呂 姑洗 太簇 仲呂 姑洗 林鐘(五声では 宮 徴 清角 角 商 清角 角 徴)
三分損益法の仲呂は、5度を11回積んだ音で、平均律のファより約21.5セント高い(ピタゴラス音律のファ 4/3 は5度を1回下りた音で、約2セント低い)。
朱載堉の平均律は、半音 n 個上を 2^(n/12) 倍にする。

ex05-十二律のモチーフ: 楽譜(音符の下に十二律の名前と五声の名前)
ex06-十二律のモチーフの音: 三分損益法 → 朱載堉の平均律 → ピタゴラス音律(ファ ＝ 4/3)。1音0.5秒、間に0.8秒の無音
ex07-低い黄鐘の上のモチーフ: 1オクターブ下の黄鐘を鳴らしたまま、ex06 と同じ順に。1音0.7秒

使い方: python s1_3_motif.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import meter, note, stream

from motif import MOTIF
from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
F5 = 1.5
LU = {"C4": "黄鐘", "D4": "太簇", "E4": "姑洗", "F4": "仲呂", "G4": "林鐘"}
WU = {"C4": "宮", "D4": "商", "E4": "角", "F4": "清角", "G4": "徴"}
SEMI = {"C4": 0, "D4": 2, "E4": 4, "F4": 5, "G4": 7}
# 三分損益法で、各律が黄鐘から5度を何回積んだ音か(仲呂は11回)
K = {"C4": 0, "G4": 1, "D4": 2, "E4": 4, "F4": 11}
PYTH_F = 4 / 3


def fold(r):
    while r >= 2:
        r /= 2
    return r


def sanfen(n):
    return C4 * fold(F5 ** K[n])


def et(n):
    return C4 * 2 ** (SEMI[n] / 12)


def pyth(n):
    return C4 * (PYTH_F if n == "F4" else fold(F5 ** K[n]))


s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for n in MOTIF:
    x = note.Note(n, quarterLength=1)
    x.addLyric(LU[n])
    x.addLyric(WU[n])
    s.append(x)
print(export(s, f"{out}/ex05-十二律のモチーフ"))

gap = ([], 0.8)
notes = []
for fn in (sanfen, et, pyth):
    notes += [(fn(n), 0.5) for n in MOTIF] + [gap]
wav = write_wav(f"{out}/ex06-十二律のモチーフの音.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
# 低い黄鐘(1オクターブ下)を伸ばし続けた上でモチーフを鳴らす版。ファ(仲呂)と低い黄鐘の4度で、うなりの違いが出る
notes = []
for fn in (sanfen, et, pyth):
    notes += [([C4 / 2, fn(n)], 0.7) for n in MOTIF] + [gap]
wav = write_wav(f"{out}/ex07-低い黄鐘の上のモチーフ.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
import math
print("仲呂", round(sanfen("F4"), 2), "平均律ファ", round(et("F4"), 2), "差", round(1200 * math.log2(sanfen("F4") / et("F4")), 1))
