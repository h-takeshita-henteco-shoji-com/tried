"""段階1-1(#196)の作曲課題の楽譜: 元のモチーフと案A〜案C を五線譜にする。

音の長さは ex07 と同じく、すべて4分音符(1音0.45秒)。
案A の11倍音は、ファより約4分の1音高い記号(半シャープ)で書き、セントを添える。
倍音列の音の平均律からのずれ(セント)を音符の下に書く: 9倍 +4、10倍 −14、11倍 ファ+51、12倍 +2。
案C は、上の段に案B を1オクターブ上で、下の段に鳴らし続ける低いド2 を書く。

ex08-a-モチーフと案A案B: 元、案A、案B を1段ずつ
ex08-b-案C: 案C(2段)

使い方: python s1_1_motif_score.py <出力フォルダ>
"""
import sys

from music21 import clef, expressions, layout, meter, note, pitch, stream

from motif import MOTIF
from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"
CENTS = {9: "+4", 10: "−14", 11: "+51", 12: "+2"}
NAME = {8: "C4", 9: "D4", 10: "E4", 11: "F4", 12: "G4"}
A = [8, 12, 11, 10, 9, 11, 10, 12]
B = [8, 12, 10, 9, 8, 10, 9, 12]


def n_from_harmonic(k, octave_up=0):
    p = pitch.Pitch(NAME[k])
    p.octave += octave_up
    if k == 11:
        p.accidental = pitch.Accidental("half-sharp")
    n = note.Note(p, quarterLength=1)
    if k in CENTS:
        n.lyric = CENTS[k]
    return n


def line(label, notes, first=False):
    out_ = []
    for i in range(0, 8, 4):
        m = stream.Measure()
        if i == 0:
            if first:
                m.append(meter.TimeSignature("4/4"))
            else:
                m.append(layout.SystemLayout(isNew=True))
            m.insert(0, expressions.TextExpression(label))
        for n in notes[i:i + 4]:
            m.append(n)
        out_.append(m)
    return out_


p = stream.Part()
p.append(clef.TrebleClef())
for m in line("元(平均律)", [note.Note(x, quarterLength=1) for x in MOTIF], first=True) \
        + line("案A 11倍音のファ", [n_from_harmonic(k) for k in A]) \
        + line("案B トゥバの倍音だけ", [n_from_harmonic(k) for k in B]):
    p.append(m)
s = stream.Score([p])
print(export(s, f"{out}/ex08-a-モチーフと案A案B"))

up, low = stream.Part(), stream.Part()
up.append(clef.TrebleClef())
low.append(clef.BassClef())
for i, ms in enumerate(line("案C 低いドの上で倍音を強める", [n_from_harmonic(k, 1) for k in B], first=True)):
    up.append(ms)
    lm = stream.Measure()
    if i == 0:
        lm.append(meter.TimeSignature("4/4"))
    d = note.Note("C2", quarterLength=4)
    if i == 0:
        d.lyric = "ずっと鳴らす"
    lm.append(d)
    low.append(lm)
low.measure(1).notes[0].tie = __import__("music21").tie.Tie("start")
low.measure(2).notes[0].tie = __import__("music21").tie.Tie("stop")
s2 = stream.Score([up, low])
s2.insert(0, layout.StaffGroup([up, low], symbol="brace"))
print(export(s2, f"{out}/ex08-b-案C"))
