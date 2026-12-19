"""段階0-3(#192): 長音階と平調子(ひらぢょうし)の音階を、同じレ(D4)から鳴らして聴き比べる。

ex01-a-長音階: レ ミ ファ# ソ ラ シ ド# レ を上って下りる(7音)
ex01-b-平調子: レ レ# ソ ラ ラ# レ を上って下りる(5音)。平調子は箏の調弦の1つで、
    壱越(D)を基準にした音は Wikipedia「平調子」による
音は12平均律。箏の音色ではなく、弦をはじいたように減衰する音を合成したもの。

使い方: python s0_3_scales.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
D4 = 293.66  # 12平均律のレ
STEP = 0.45  # 1音の秒数


def pluck(f, sec=1.2):
    """弦をはじいたように、すぐ減衰する音。高い倍音ほど早く消える。"""
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k)) / k for k in range(1, 7))
    return y * np.minimum(1, t / 0.003)


def scale(name, semitones):
    ups = semitones + [12]
    seq = ups + ups[-2::-1]  # 上って下りる
    y = np.zeros(int((len(seq) * STEP + 1.5) * RATE))
    for i, s in enumerate(seq):
        x = pluck(D4 * 2 ** (s / 12))
        j = int(i * STEP * RATE)
        y[j:j + len(x)] += x[:len(y) - j]
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", f"{out}/{name}.mp3"], check=True)


scale("ex01-a-長音階", [0, 2, 4, 5, 7, 9, 11])
scale("ex01-b-平調子", [0, 1, 5, 7, 8])
