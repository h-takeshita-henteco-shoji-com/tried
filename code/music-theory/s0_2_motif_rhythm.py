"""段階0-2(#191)の作曲課題: 共通のモチーフにリズムを付けて、楽譜と音にする。

使い方: python s0_2_motif_rhythm.py <出力フォルダ> <ファイル名> <拍子> "<長さの並び>"
    長さは8分音符いくつ分かで書く。4分音符=2、8分音符=1、16分音符=0.5、付点4分音符=3、2分音符=4、付点2分音符=6、全音符=8
    休符は「休2」のように頭に「休」を付ける。音の数(休符を除く)はモチーフと同じ8つが基本
    音が8つより多いときは、モチーフの頭に戻ってくり返す。合計が小節の倍数でないときは、最後に休符を足して埋める
    例: python s0_2_motif_rhythm.py out ex15-課題の元 4/4 "2 2 2 2 2 2 2 2"
音: メロディーに、拍の位置を打つ低いドを小さく重ねる(小節の頭だけ少し強く)。最後に低いドなしでもう1回。8分音符1つは0.25秒
"""
import sys
from fractions import Fraction
from itertools import cycle

from music21 import clef, meter, note, stream

from motif import MOTIF
from score import export
from tone import write_events

out, name, ts, spec = sys.argv[1:5]
E8 = 0.25
items = []  # (音名 または None, 8分音符いくつ分)
it = cycle(MOTIF)
for tok in spec.split():
    rest = tok.startswith("休")
    items.append((None if rest else next(it), Fraction(tok.lstrip("休"))))

num, den = map(int, ts.split("/"))
bar = Fraction(num * 8, den)  # 1小節が8分音符いくつ分か
beat = Fraction(3) if den == 8 and num % 3 == 0 else Fraction(8, den)  # 6/8 などは8分音符3つで1拍
total = sum(ln for _, ln in items)
if total % bar:
    pad = bar - total % bar
    print(f"合計 {total} を小節の倍数にするため、最後に休符 {pad} を足した")
    items.append((None, pad))
    total += pad

p = stream.Part()
p.append(clef.TrebleClef())
p.append(meter.TimeSignature(ts))
for n, ln in items:
    p.append(note.Rest(quarterLength=ln / 2) if n is None else note.Note(n, quarterLength=ln / 2))
print(export(p.makeNotation(), f"{out}/{name}", title=f"モチーフにリズムを付ける({ts})"))


def hz(n):
    return note.Note(n).pitch.frequency


events, t = [], 0.0
for with_beat in (True, False):
    if with_beat:
        k = Fraction(0)
        while k < total:
            events.append((t + float(k) * E8, hz("C3"), float(beat) * E8 * 0.5, 0.5 if k % bar == 0 else 0.25))
            k += beat
    for n, ln in items:
        if n:
            events.append((t, hz(n), float(ln) * E8 * 0.9, 0.9))
        t += float(ln) * E8
    t += 1.5
print(write_events(f"{out}/{name}.wav", events))
