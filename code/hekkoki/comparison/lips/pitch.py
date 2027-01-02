"""python pitch.py 音声のフォルダ 出力.json [ファイル名の形] : 台詞ごとの声の高さ(半音。中央値を0)を10msごとに測る。praat-parselmouth を使う。"""

import json
import sys
from pathlib import Path

import numpy as np
import parselmouth

out = {}
for p in sorted(Path(sys.argv[1]).glob(sys.argv[3] if len(sys.argv) > 3 else "sayo-?.wav")):
    f = parselmouth.Sound(str(p)).to_pitch(time_step=0.01, pitch_floor=100, pitch_ceiling=600)
    t, v = f.xs(), f.selected_array["frequency"]
    on = v > 0
    out[p.stem] = [[round(float(a), 3), round(float(12 * np.log2(b / np.median(v[on]))), 2)] for a, b in zip(t[on], v[on])]
    print(p.stem, "中央値", round(float(np.median(v[on]))), "Hz")
Path(sys.argv[2]).write_text(json.dumps(out))
