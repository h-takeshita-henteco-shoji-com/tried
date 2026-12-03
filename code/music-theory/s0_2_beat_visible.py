"""段階0-2(#191): Row, Row, Row Your Boat を 3/4 で、拍の頭が見える決まりどおりの書き方にする。

ex13-b は music21 が付点4分音符をそのまま書いたので、2拍目の途中から始まる音が拍の頭をまたいでいた。
ここでは、拍の途中から始まって次の拍の頭をまたぐ音を、拍の頭で分けてタイ(音をつなぐ弧)でつなぐ。
拍の頭から始まる音(付点4分音符、付点2分音符など)は、そのまま1つの音符で書く。
ex20: 3/4 の決まりどおりの書き方。音は ex13-b と同じ
"""
import sys

from music21 import clef, meter, note, stream, tie

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"
TUNE = [("C5", 3), ("C5", 3), ("C5", 2), ("D5", 1), ("E5", 3),
        ("E5", 2), ("D5", 1), ("E5", 2), ("F5", 1), ("G5", 6),
        ("C6", 1), ("C6", 1), ("C6", 1), ("G5", 1), ("G5", 1), ("G5", 1),
        ("E5", 1), ("E5", 1), ("E5", 1), ("C5", 1), ("C5", 1), ("C5", 1),
        ("G5", 2), ("F5", 1), ("E5", 2), ("D5", 1), ("C5", 6)]
BEAT = 2  # 3/4 の1拍は8分音符2つ

p = stream.Part()
p.append(clef.TrebleClef())
p.append(meter.TimeSignature("3/4"))
pos = 0
for name, ln in TUNE:
    if pos % BEAT and (pos % BEAT) + ln > BEAT:  # 拍の途中から始まり、次の拍の頭をまたぐ
        first = BEAT - pos % BEAT
        a = note.Note(name, quarterLength=first / 2)
        b = note.Note(name, quarterLength=(ln - first) / 2)
        a.tie, b.tie = tie.Tie("start"), tie.Tie("stop")
        p.append([a, b])
    else:
        p.append(note.Note(name, quarterLength=ln / 2))
    pos += ln
p.makeMeasures(inPlace=True)
p.makeBeams(inPlace=True)
print(export(p, f"{out}/ex20-4分の3拍子-拍が見える書き方",
             title="Row, Row, Row Your Boat(4分の3拍子 3/4、拍の頭が見える書き方)"))
