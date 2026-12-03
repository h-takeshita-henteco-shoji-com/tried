"""段階0-1(#190)の図と音を作る。

1. ex01: 聖ヨハネ賛歌の6つの句の最初の音。句ごとに1音ずつ上がり、ドレミの元になった
2. ex02: 同じ「真ん中のド(C4)」を、ト音記号・ヘ音記号・ハ音記号で書く
3. ex03: ト音記号とヘ音記号の大譜表で、C3〜C5 の音名を並べる

旋律の全体は載せない。確かな資料で確かめた部分(各句の最初の音)だけを譜にする。
"""
import sys

from music21 import clef, layout, meter, note, stream

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# 1. 6つの句の最初の音と、その音で歌う音節
s = stream.Part()
s.append(meter.TimeSignature("6/4"))
s.timeSignature.style.hideObjectOnPrint = True
for p, syl in zip(["C4", "D4", "E4", "F4", "G4", "A4"],
                  ["UT queant", "RE-sonare", "MI-ra", "FA-muli", "SOL-ve", "LA-bii"]):
    n = note.Note(p, quarterLength=1)
    n.lyric = syl
    s.append(n)
export(s, f"{out}/ex01-6つの句の最初の音", title="聖ヨハネ賛歌 各句の最初の音")

# 2. 同じ C4 を3つの音部記号で
s = stream.Part()
s.append(meter.TimeSignature("1/4"))
s.timeSignature.style.hideObjectOnPrint = True
for c, label in [(clef.TrebleClef(), "ト音記号"), (clef.BassClef(), "ヘ音記号"), (clef.AltoClef(), "ハ音記号")]:
    m = stream.Measure()
    m.append(c)
    n = note.Note("C4", quarterLength=1)
    n.lyric = label
    m.append(n)
    s.append(m)
export(s, f"{out}/ex02-音部記号と真ん中のド", title="同じ「真ん中のド」を3つの音部記号で書く")

# 3. 大譜表に C3〜C5 の白鍵
names = {"C": "ド", "D": "レ", "E": "ミ", "F": "ファ", "G": "ソ", "A": "ラ", "B": "シ"}
upper, lower = stream.Part(), stream.Part()
upper.append(clef.TrebleClef())
lower.append(clef.BassClef())
for part in (upper, lower):
    part.append(meter.TimeSignature("15/4"))
    part.timeSignature.style.hideObjectOnPrint = True
for p in ["C3", "D3", "E3", "F3", "G3", "A3", "B3", "C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]:
    n = note.Note(p, quarterLength=1)
    n.lyric = f"{names[p[0]]}\n{p}"
    r = note.Rest(quarterLength=1)
    r.style.hideObjectOnPrint = True
    if note.Note(p).pitch.midi >= 60:
        upper.append(n); lower.append(r)
    else:
        upper.append(r); lower.append(n)
sc = stream.Score([upper, lower])
sc.insert(0, layout.StaffGroup([upper, lower], symbol="brace"))
export(sc, f"{out}/ex03-大譜表の音名", title="ト音記号とヘ音記号の音名(C3〜C5)")

# 4. ハ音記号は、置く線を変えられる。どれも記号の中心の線が C4
s = stream.Part()
s.append(meter.TimeSignature("1/4"))
s.timeSignature.style.hideObjectOnPrint = True
for c, label in [(clef.SopranoClef(), "ソプラノ記号"), (clef.AltoClef(), "アルト記号"), (clef.TenorClef(), "テノール記号")]:
    m = stream.Measure()
    m.append(c)
    n = note.Note("C4", quarterLength=1)
    n.lyric = label
    m.append(n)
    s.append(m)
export(s, f"{out}/ex05-動くハ音記号", title="ハ音記号は置く線を変えられる(どれも真ん中のド)")

# 5. ト音記号の読み方。ソ(G4)の線を赤くし、線と間の音名を並べる
def treble_row(pitches, labels, red=("G4",), ql=1):
    """ql は1音の長さ。音が少ない図は長くして、横の間隔を広げる"""
    s = stream.Part()
    s.append(clef.TrebleClef())
    s.append(meter.TimeSignature(f"{int(len(pitches) * ql)}/4"))
    s.timeSignature.style.hideObjectOnPrint = True
    for p, lab in zip(pitches, labels):
        n = note.Note(p, quarterLength=ql)
        n.stemDirection = "noStem"
        n.lyric = lab
        if p in red:
            n.style.color = "#d00000"
        s.append(n)
    return s

export(treble_row(["E4", "G4", "B4", "D5", "F5"], ["ミ", "ソ", "シ", "レ", "ファ"], ql=4),
       f"{out}/ex07-線の上の音", title="線の上の音(赤=渦の中心のソ)")
export(treble_row(["F4", "A4", "C5", "E5"], ["ファ", "ラ", "ド", "ミ"], red=(), ql=4),
       f"{out}/ex08-間の音", title="間の音")
export(treble_row(["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"],
                  ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"]),
       f"{out}/ex09-ソから数える", title="ソの線から、線→間→線…と1つずつ数える")
