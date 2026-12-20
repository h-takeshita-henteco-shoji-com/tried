"""段階1-1(#196): 基音に倍音を足したり消したりして、聞こえ方を比べる。

基音は ラ2(110Hz)。1区間は1.5秒。倍音の大きさは 1/k(k は何倍か)。
倍音は30ミリ秒かけて足し、30ミリ秒かけて消す(クリック音を出さないため)。
区間ごとに音量(実効値)をそろえる。足した瞬間や消した瞬間の音量の変化が、音色の違いと紛れないようにするため。

ex02-倍音を1つずつ足す: 基音だけ → +2倍 → +3倍 → … → +8倍(8区間、12秒)
ex03-倍音を足してから消す: ex02 のあと、8倍 → 7倍 → … → 2倍の順に1つずつ消し、基音だけに戻す(15区間)
ex04-倍音を差し替える: 基音だけ → 基音+2倍 → 基音+3倍(2倍は消す) → … → 基音+8倍(8区間)

使い方: python s1_1_add_harmonics.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
F0, STEP, TOP = 110.0, 1.5, 8
RAMP = 0.03


def render(sections, name):
    """sections は区間ごとの「鳴らす倍音の番号の集合」の並び。"""
    seg = int(RATE * STEP)
    n = seg * len(sections)
    t = np.arange(n) / RATE
    y = np.zeros(n)
    w = int(RATE * RAMP)
    for k in range(1, TOP + 1):
        gate = np.repeat([1.0 if k in s else 0.0 for s in sections], seg)
        gate = np.convolve(np.pad(gate, w, mode="edge"), np.ones(w) / w, mode="same")[w:-w]  # 足し消しをなめらかに
        y += gate * np.sin(2 * np.pi * F0 * k * t) / k
    rms = np.array([np.sqrt(np.mean(y[i * seg:(i + 1) * seg] ** 2)) for i in range(len(sections))])
    gain = np.repeat(1 / rms, seg)
    gain = np.convolve(np.pad(gain, w, mode="edge"), np.ones(w) / w, mode="same")[w:-w]
    y = y * gain
    i = np.arange(n)
    y *= np.clip(np.minimum(i / (RATE * 0.02), (n - i) / (RATE * 0.3)), 0, 1)
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.4))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)


add = [set(range(1, k + 1)) for k in range(1, TOP + 1)]            # {1}, {1,2}, … {1..8}
render(add, "ex02-倍音を1つずつ足す")
render(add + add[-2::-1], "ex03-倍音を足してから消す")              # … {1..8}, {1..7}, … {1}
render([{1}] + [{1, k} for k in range(2, TOP + 1)], "ex04-倍音を差し替える")
