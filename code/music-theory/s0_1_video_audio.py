"""段階0-1(#190): 解説動画(へんロボ)で鳴らす音を作る。

v-wolf:  ピタゴラス音律のウルフの5度(1.4798倍)を3秒
v-et5:   12平均律の5度(2の12分の7乗倍)を3秒
v-heads: 聖ヨハネ賛歌の6つの句の最初の音(ド レ ミ ファ ソ ラ)
v-hymn:  聖ヨハネ賛歌の第1節(hymn.py の書き起こしを、そのまま鳴らす)
"""
import sys

from music21 import pitch

from hymn import PHRASES
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
COMMA = 1.5 ** 12 / 2 ** 7      # ピタゴラス・コンマ(約1.0136)

lo = C4 * 2 ** (8 / 12)          # ソ♯の辺り
write_wav(f"{out}/v-wolf.wav", [([lo, lo * 1.5 / COMMA], 3.0)])
write_wav(f"{out}/v-et5.wav", [([C4, C4 * 2 ** (7 / 12)], 3.0)])
write_wav(f"{out}/v-heads.wav", [(C4 * 2 ** (n / 12), 0.8) for n in (0, 2, 4, 5, 7, 9)])

notes = []
for phrase in PHRASES:
    for pitches, _ in phrase:
        for p in (pitches if isinstance(pitches, list) else [pitches]):
            notes.append((pitch.Pitch(p).frequency, 0.42))
    notes.append(([], 0.45))
write_wav(f"{out}/v-hymn.wav", notes)
print("ok")
