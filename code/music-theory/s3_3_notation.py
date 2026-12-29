"""段階3-3(#212)の座学の補い: 比の段階(ex01)を、譜面に書く。

ex13-比の段階の譜面: ド ミ ソ ラ ド ラ ソ ミ の1小節を、1:1、3:2、2:1、3:1 の書き方で並べ、最後に、ふつうの書き方(均等な8分音符と「Swing」の指示)を置く
使い方: python s3_3_notation.py <出力フォルダ>
"""
import sys
import tempfile

from music21 import clef, duration, expressions, layout, meter, note, stream

import score

out = sys.argv[1] if len(sys.argv) > 1 else "out"
P = ["C4", "E4", "G4", "A4", "C5", "A4", "G4", "E4"]
# (書き出す文字, 長い音の種類と付点, 短い音の種類と付点, 連符)
WAYS = [("1 : 1　8分音符2つ", ("eighth", 0), ("eighth", 0), None), ("3 : 2　5連符を、3つ分と2つ分", ("eighth", 1), ("eighth", 0), (5, 4, "16th")),
        ("2 : 1　3連符を、2つ分と1つ分", ("quarter", 0), ("eighth", 0), (3, 2, "eighth")), ("3 : 1　付点8分音符と16分音符", ("eighth", 1), ("16th", 0), None),
        ("Swing　ふつうの書き方。比は書かない", ("eighth", 0), ("eighth", 0), None)]


def dur(kind, tup):
    d = duration.Duration(type=kind[0], dots=kind[1])
    if tup:
        d.appendTuplet(duration.Tuplet(tup[0], tup[1], tup[2]))
    return d


part = stream.Part()
for i, (name, long, short, tup) in enumerate(WAYS):
    m = stream.Measure(number=i + 1)
    if i == 0:
        m.append(clef.TrebleClef())
        m.append(meter.TimeSignature("4/4"))
    else:
        m.insert(0, layout.SystemLayout(isNew=True))
    t = expressions.TextExpression(name)
    t.style.fontSize, t.style.fontWeight, t.placement = 14, "bold", "above"
    m.insert(0, t)
    at = 0.0
    for b in range(4):
        pair = [note.Note(P[b * 2]), note.Note(P[b * 2 + 1])]
        for n, k in zip(pair, (long, short)):
            n.duration = dur(k, tup)
        if tup:
            pair[0].duration.tuplets[0].type, pair[1].duration.tuplets[0].type = "start", "stop"
        if long[0] != "quarter":
            pair[0].beams.fill(long[0], type="start")
            pair[1].beams.fill(short[0], type="stop")
            if short[0] == "16th":
                pair[0].beams.fill("eighth", type="start")
                pair[1].beams.fill("16th", type="stop")
                pair[1].beams.setByNumber(2, "partial", "left")
        for n in pair:
            m.insert(at, n)
            at = round(at + float(n.quarterLength), 6)
    part.append(m)
s = stream.Score([part])
# 最後の段も、ほかの段と同じ幅にする
style = tempfile.NamedTemporaryFile("w", suffix=".mss", delete=False)
style.write(open(score.STYLE).read().replace("<Style>", "<Style>\n    <lastSystemFillLimit>0</lastSystemFillLimit>", 1))
style.close()
score.STYLE = style.name
print(score.export(s, f"{out}/ex13-比の段階の譜面"))
