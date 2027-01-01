"""段階3-8(#217): ポリメーターを楽譜で見る。「Kashmir」と同じ、3拍のまとまり × 4拍子のドラム、という重ね方の見本。

曲の旋律は写していない。上の段の音(ド ド ミ ミ ソ ソ)は、この回のために作った。ドラムは、1拍目と3拍目がバスドラム、2拍目と4拍目がスネアの、一般的な8ビート。
ex01-3拍と4拍の楽譜: 3小節(12拍)。数字は、それぞれの段の拍の数え方。赤がまとまりの頭
ex02-3拍と4拍の音: 上の段だけ(12拍) → ドラムだけ(12拍) → 同時に(24拍)。四分音符 = 84
使い方: python s3_8_polymeter.py <出力フォルダ>
"""
import sys

from music21 import clef, layout, meter, note, percussion, stream

from drums import HAT, KICK, SNARE, Track, hz, pluck
from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"
RED = "#d00000"
PITCH = ["C3", "C3", "E3", "E3", "G3", "G3"]
SEMI = [-12, -12, -8, -8, -5, -5]

up, dr = stream.Part(), stream.Part()
up.partName, dr.partName = "ギターの役", "ドラムの役"
for b in range(3):
    m, d = stream.Measure(number=b + 1), stream.Measure(number=b + 1)
    if b == 0:
        m.append([clef.BassClef(), meter.TimeSignature("4/4")])
        d.append([clef.PercussionClef(), meter.TimeSignature("4/4")])
    for i in range(8):
        k = b * 8 + i
        n = note.Note(PITCH[k % 6], quarterLength=0.5)
        if k % 2 == 0:
            n.lyric = str(k % 6 // 2 + 1)
        if k % 6 == 0:
            n.style.color = RED
            n.lyrics[0].style.color = RED
        m.append(n)
    for i in range(8):
        hat = note.Unpitched(displayName="G5")
        hat.notehead = "x"
        low = note.Unpitched(displayName="F4" if i % 4 == 0 else "C5") if i % 2 == 0 else None
        c = percussion.PercussionChord([hat] + ([low] if low else []), quarterLength=0.5)
        if i % 2 == 0:
            c.lyric = str(i // 2 + 1)
        if i == 0:
            c.style.color = RED
            c.lyrics[0].style.color = RED
            for x in c.notes:
                x.style.color = RED
        d.append(c)
    up.append(m), dr.append(d)
s = stream.Score([up, dr])
s.insert(0, layout.StaffGroup([up, dr], symbol="bracket", barTogether=True))
print([str(p).split("/")[-1] for p in export(s, f"{out}/ex01-3拍と4拍の楽譜", title="ギターの役も、4分の4拍子の枠に入れて書いた場合")])

t = Track(84)


def riff(at, beats):
    for k in range(beats * 2):
        t.add(pluck(hz(SEMI[k % 6]), t.beat * 0.45), at + k / 2, 0.62 if k % 6 == 0 else 0.4)


def beat(at, beats):
    for k in range(beats * 2):
        t.add(HAT, at + k / 2, 0.22)
        if k % 2 == 0:
            t.add(KICK if k // 2 % 2 == 0 else SNARE, at + k / 2, 0.95 if k % 8 == 0 else 0.7)


riff(0, 12), beat(13, 12), riff(26, 24), beat(26, 24)
t.add(pluck(hz(-12), 1.5), 50, 0.62), t.add(KICK, 50, 0.95)
print([round(x * t.beat, 1) for x in (0, 13, 26, 38, 50)])
t.save(f"{out}/ex02-3拍と4拍の音.wav")
