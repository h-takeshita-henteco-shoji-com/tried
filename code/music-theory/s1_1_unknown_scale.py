"""段階1-1(#196): 架空の楽器(s1_1_unknown_instrument.py)で、ドレミファソラシドを鳴らす。

下のドは ド4(261.63Hz)。音階は平均律の長音階(半音の数 0 2 4 5 7 9 11 12)。
  普通の音階: 1オクターブ＝2倍。半音は 2^(1/12) 倍
  広げた音階: 1オクターブ＝2.1倍。半音は 2.1^(1/12) 倍(架空の楽器の倍音が重なる「広げた1オクターブ」に合わせた音階)

ex21-架空の楽器でドレミ: 次の3つを、間に0.8秒の無音を入れて鳴らす。
各組は、ドレミファソラシドを1音0.45秒で鳴らし、最後に下のドと上のドを同時に1.5秒鳴らす。
  A. 普通の楽器 × 普通の音階
  B. 架空の楽器 × 普通の音階
  C. 架空の楽器 × 広げた音階

使い方: python s1_1_unknown_scale.py <出力フォルダ>
"""
import math
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4, K = 261.63, 10
S = math.log2(2.1)
STEPS = [0, 2, 4, 5, 7, 9, 11, 12]


def note(f0, stretched, sec):
    t = np.arange(int(RATE * sec)) / RATE
    y = np.zeros_like(t)
    for k in range(1, K + 1):
        f = f0 * (k ** S if stretched else k)
        y += np.exp(-t * (0.8 + 0.25 * k)) / k ** 0.8 * np.sin(2 * np.pi * f * t)
    return y * np.clip(np.minimum(t / 0.005, (sec - t) / 0.05), 0, 1)


def run(stretched_inst, octave):
    fs = [C4 * octave ** (s / 12) for s in STEPS]
    y = np.concatenate([note(f, stretched_inst, 0.45) for f in fs])
    both = note(fs[0], stretched_inst, 1.5) + note(fs[-1], stretched_inst, 1.5)
    return np.concatenate([y, np.zeros(int(RATE * 0.2)), both])


parts = [run(False, 2.0), run(True, 2.0), run(True, 2.1)]
peak = max(np.max(np.abs(p)) for p in parts)
gap = np.zeros(int(RATE * 0.8))
y = np.concatenate(sum([[p / peak, gap] for p in parts], []))
wav = f"{out}/ex21-架空の楽器でドレミ.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
