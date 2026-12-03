"""段階0-1(#190)の確認問題の図と音。答えは log.md に書く。"""
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# 問1: ト音記号の音を読む
s = stream.Part()
s.append(clef.TrebleClef())
s.append(meter.TimeSignature("16/4"))
s.timeSignature.style.hideObjectOnPrint = True
for p, lab in zip(["A4", "C4", "E5", "F4"], ["①", "②", "③", "④"]):
    n = note.Note(p, quarterLength=4)
    n.lyric = lab
    s.append(n)
export(s, f"{out}/q1-音名を読む", title="問1 ①〜④の音名は?")

# 問4: どちらが ut re mi fa sol la(全・全・半・全・全)か
c4 = 261.63
seq = lambda steps: [(c4 * 2 ** (k / 12), 0.5) for k in steps]
A = seq([0, 2, 3, 5, 7, 9])   # 全・半・全・全・全
B = seq([0, 2, 4, 5, 7, 9])   # 全・全・半・全・全
print(write_wav(f"{out}/q4-聴き分け.wav", A + [([], 1.2)] + B))
