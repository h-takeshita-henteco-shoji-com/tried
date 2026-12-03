"""段階0-1(#190): 音程(度)の数え方の図。

ドと、ドから数えた各音を同時に鳴らす和音で並べ、度・半音の数・純正な周波数の比を添える。
度は、両端の音を含めて音名を数える(ドとドは同じ音なので1度。0度はない)。
"""
import sys

from music21 import chord, clef, meter, stream

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"

ROWS = [  # (上の音, 度, 半音の数, 純正な比)
    ("C4", "1度", 0, "1:1"), ("D4", "2度", 2, "9:8"), ("E4", "3度", 4, "5:4"), ("F4", "4度", 5, "4:3"),
    ("G4", "5度", 7, "3:2"), ("A4", "6度", 9, "5:3"), ("B4", "7度", 11, "15:8"), ("C5", "8度", 12, "2:1"),
]
s = stream.Part()
s.append(clef.TrebleClef())
s.append(meter.TimeSignature(f"{len(ROWS) * 2}/4"))
s.timeSignature.style.hideObjectOnPrint = True
for top, deg, semi, ratio in ROWS:
    c = chord.Chord(["C4", top] if top != "C4" else ["C4"], quarterLength=2)
    c.lyric = f"{deg}\n半音{semi}\n{ratio}"
    s.append(c)
export(s, f"{out}/ex19-ドから数えた音程", title="ドから数えた音程")
