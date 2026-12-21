"""段階2-1(#204): 「So What」と同じ、レを中心にしたドリア旋法の音。

ex29-レのドリア旋法: 低いレを鳴らし続けたまま、レから上のレまで白鍵を上がって下がる(「So What」の1〜16小節目と25〜32小節目の音)
  → 続けて、ミ♭を中心にしたドリア旋法(ミ♭ ファ ソ♭ ラ♭ シ♭ ド レ♭ ミ♭。17〜24小節目の音)
  → 最後にレのドリア旋法に戻る。曲の AABA の順で、音階を A → B → A と鳴らす
使い方: python s2_1_dorian_d.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
D3 = 146.83
DOR = [0, 2, 3, 5, 7, 9, 10, 12]


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


parts = []
for shift in (0, 1, 0):
    base = D3 * 2 ** (shift / 12)
    seq = DOR + DOR[-2::-1]
    mel = np.concatenate([tone(base * 2 * 2 ** (s / 12), 0.45) for s in seq])
    parts += [mel + tone(base, len(mel) / RATE, 0.6), np.zeros(int(RATE * 0.8))]
w = f"{out}/ex29-レのドリア旋法.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
