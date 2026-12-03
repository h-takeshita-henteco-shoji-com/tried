"""段階0-1(#190): ミ-ファが半音の音階と、そうでない音階を聴き比べる。

1. 長音階     ド レ ミ ファ ソ ラ シ ド(全全半全全全半)
2. リディア旋法 ド レ ミ ファ♯ ソ ラ シ ド(全全全半全全半)。ファをファ♯にしたもの
3. 全音音階   ド レ ミ ファ♯ ソ♯ ラ♯ ド(全全全全全全)。全部を全音にしたもの。6音しかない
それぞれ、音階のあとに共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、その音階に移して鳴らす。
"""
import sys

from motif import MOTIF
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
f = lambda s: C4 * 2 ** (s / 12)
SCALES = {
    "長音階": {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11},
    "リディア旋法": {"C": 0, "D": 2, "E": 4, "F": 6, "G": 7, "A": 9, "B": 11},
    "全音音階": {"C": 0, "D": 2, "E": 4, "F": 6, "G": 8, "A": 10, "B": 10},
}
notes = []
for name, m in SCALES.items():
    scale = sorted(set(m.values())) + [12]
    notes += [(f(s), 0.32) for s in scale] + [([], 0.6)]
    notes += [(f(m[p[0]]), 0.42) for p in MOTIF] + [([], 1.4)]
print(write_wav(f"{out}/ex23-半音の位置を変えた音階.wav", notes))
