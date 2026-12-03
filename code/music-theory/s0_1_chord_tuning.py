"""段階0-1(#190): 純正律の鍵盤では、調によって和音が濁ることを確かめる。

ハ長調に合わせた純正律(ド1 レ9/8 ミ5/4 ファ4/3 ソ3/2 ラ5/3 シ15/8)で鍵盤を調律したとする。
1. ドミソ(ハ長調の主和音): 純正律 → 平均律。純正律のほうがうならない
2. レファラ(ニ短調の主和音): 純正律 → 平均律。純正律では レ-ラ が 40:27(約680セント)で、
   純正な5度(702セント)より約22セント狭く、強くうなる
"""
import sys

from tone import cents_to_ratio, write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
JUST = {"C": 1, "D": 9 / 8, "E": 5 / 4, "F": 4 / 3, "G": 3 / 2, "A": 5 / 3}
EQUAL = {"C": 0, "D": 200, "E": 400, "F": 500, "G": 700, "A": 900}
just = lambda names: [C4 * JUST[n] for n in names]
equal = lambda names: [C4 * cents_to_ratio(EQUAL[n]) for n in names]
rest = ([], 0.8)
notes = [
    (just("CEG"), 2.5), rest, (equal("CEG"), 2.5), ([], 1.5),
    (just("DFA"), 2.5), rest, (equal("DFA"), 2.5),
]
print(write_wav(f"{out}/ex15-純正律の鍵盤と和音.wav", notes))
