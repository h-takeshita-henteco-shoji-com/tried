"""段階1-2(#197)の作曲課題の完成案: 案B(低いドを伸ばす)と案C(5度下を重ねる)を合わせた3声。

上の声: モチーフ ド ソ ファ ミ レ ファ ミ ソ(ド4 から)
中の声: 上の声の5度下(ピタゴラス音律では ×2/3、平均律では半音7個下)
下の声: ド3 を伸ばし続ける
学習者が「B+C」と指示した(#197)。1音0.6秒、最後の音は2倍。

ex17-完成-案BとC: ピタゴラス音律 → 1秒の無音 → 平均律
ex18-完成-案BとC: 楽譜(3段。中の声のファの5度下は シ♭)

使い方: python s1_2_motif_bc.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import clef, layout, meter, note, stream

from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
PYTH = {"ド": 1, "レ": 9 / 8, "ミ": 81 / 64, "ファ": 4 / 3, "ソ": 3 / 2}
SEMI = {"ド": 0, "レ": 2, "ミ": 4, "ファ": 5, "ソ": 7}
MOTIF = ["ド", "ソ", "ファ", "ミ", "レ", "ファ", "ミ", "ソ"]
DUR = 0.6


def melody_f(n, pyth):
    return C4 * (PYTH[n] if pyth else 2 ** (SEMI[n] / 12))


def piece(pyth):
    notes = []
    for i, n in enumerate(MOTIF):
        m = melody_f(n, pyth)
        low = m * 2 / 3 if pyth else m * 2 ** (-7 / 12)
        notes.append(([C4 / 2, low, m], DUR * (2 if i == len(MOTIF) - 1 else 1)))
    return notes


wav = write_wav(f"{out}/ex17-完成-案BとC.wav", piece(True) + [([], 1.0)] + piece(False) + [([], 0.5)])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print(wav)

# 楽譜: 4分音符で8音(2小節)、最後は2分音符にせず、ex16 と同じ並びで書く
NAME = {"ド": "C4", "レ": "D4", "ミ": "E4", "ファ": "F4", "ソ": "G4"}
LOW = {"ド": "F3", "レ": "G3", "ミ": "A3", "ファ": "B-3", "ソ": "C4"}
top, mid, bot = stream.Part(), stream.Part(), stream.Part()
top.append(clef.TrebleClef())
mid.append(clef.BassClef())
bot.append(clef.BassClef())
for b in range(2):
    mt, mm, mb = stream.Measure(), stream.Measure(), stream.Measure()
    if b == 0:
        for m in (mt, mm, mb):
            m.append(meter.TimeSignature("4/4"))
    for n in MOTIF[b * 4:(b + 1) * 4]:
        mt.append(note.Note(NAME[n], quarterLength=1))
        mm.append(note.Note(LOW[n], quarterLength=1))
    d = note.Note("C3", quarterLength=4)
    mb.append(d)
    top.append(mt)
    mid.append(mm)
    bot.append(mb)
s = stream.Score([top, mid, bot])
s.insert(0, layout.StaffGroup([top, mid, bot], symbol="bracket"))
print(export(s, f"{out}/ex18-完成-案BとC"))
