"""段階0-4(#195): 1つの矩形波で和音の音を切り替える速さを変えて、和音に聞こえるかを聴き比べる。

和音は G(ソ シ レ)。それぞれ2秒ずつ、順に鳴らす。
  1. 16分音符ごと(1分に120拍で、1音0.125秒)に切り替える。ex06 のアルペジオと同じ速さ
  2. 1コマごと(60分の1秒、約17ミリ秒)に切り替える
  3. 3つの矩形波で同時に鳴らす(ファミコンなら矩形波2つと三角波を使い切る鳴らし方。比べるための基準)
すばやい分散和音で和音をまねる方法は、Wikipedia「Chiptune」(英語版)による。どの速さで和音に聞こえ始めるかは、ここで聴いて確かめる。

ex07-アルペジオの速さ: 1 → 2 → 3 の順に、間に0.5秒の無音を入れて鳴らす

使い方: python s0_4_arpeggio.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
G = [392.00, 493.88, 587.33]  # ソ4 シ4 レ5
SEC = 2.0


def square(f, n, phase0=0.0):
    t = np.arange(n) / RATE
    return np.where((phase0 + t * f) % 1 < 0.25, 1.0, -1.0)


def arpeggio(step):
    n_total, n_step = int(RATE * SEC), int(RATE * step)
    y = np.zeros(n_total)
    phase = 0.0
    for i, j in enumerate(range(0, n_total, n_step)):
        f = G[i % 3]
        n = min(n_step, n_total - j)
        y[j:j + n] = square(f, n, phase)
        phase = (phase + n / RATE * f) % 1
    return y * 0.25


chord = sum(square(f, int(RATE * SEC)) for f in G) * 0.25 / 3 * 1.6
gap = np.zeros(int(RATE * 0.5))
fade = lambda x: x * np.clip(np.minimum(np.arange(len(x)) / (RATE * 0.005), (len(x) - np.arange(len(x))) / (RATE * 0.02)), 0, 1)
y = np.concatenate([fade(arpeggio(0.125)), gap, fade(arpeggio(1 / 60)), gap, fade(chord), gap])
wav = f"{out}/ex07-アルペジオの速さ.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
