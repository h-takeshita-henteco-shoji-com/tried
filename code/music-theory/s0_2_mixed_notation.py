"""段階0-2(#191): 2拍と3拍が混ざるリズムを、楽譜でどう書くかを並べる。

ex07-a: 4分の5拍子。まとまりの頭(1拍目と4拍目)にアクセント(>)を付け、3+2 を示す
ex07-b: 変拍子。小節ごとに拍子記号を書き換える(2/4 → 3/4 → 3/4 → 2/4)
ex07-c: 8分の6拍子と4分の3拍子の交互。同じ6つの8分音符を、連桁(音符をつなぐ横線)で 3+3 と 2+2+2 に分けて見せる
音はすべてド。拍子記号と連桁の違いだけを見るため
"""
import sys

from music21 import articulations, clef, meter, note, stream

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"


def part(bars):
    """bars は (拍子記号, 音符の長さの並び, アクセントを付ける位置) の並び。"""
    p = stream.Part()
    p.append(clef.TrebleClef())
    last = None
    for ts, lengths, accents in bars:
        m = stream.Measure()
        if ts != last:
            m.append(meter.TimeSignature(ts))
            last = ts
        for i, ql in enumerate(lengths):
            n = note.Note("C5", quarterLength=ql)
            if i in accents:
                n.articulations.append(articulations.Accent())
            m.append(n)
        p.append(m)
    p.makeBeams(inPlace=True)
    return p


print(export(part([("5/4", [1] * 5, {0, 3})] * 4), f"{out}/ex07-a-5拍子", title="4分の5拍子(3+2)"))
print(export(part([("2/4", [1] * 2, {0}), ("3/4", [1] * 3, {0}), ("3/4", [1] * 3, {0}), ("2/4", [1] * 2, {0})]),
             f"{out}/ex07-b-変拍子", title="変拍子: 小節ごとに拍子記号を書き換える"))
print(export(part([("6/8", [0.5] * 6, {0, 3}), ("3/4", [0.5] * 6, {0, 2, 4})] * 2),
             f"{out}/ex07-c-6拍子と3拍子の交互", title="8分の6拍子(3+3)と4分の3拍子(2+2+2)の交互"))
