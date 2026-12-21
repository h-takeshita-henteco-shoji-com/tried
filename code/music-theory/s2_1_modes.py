"""段階2-1(#204): 教会旋法を、鍵盤の白鍵だけで見る図と音。

7つの旋法は、どれも白鍵の7音だけを使い、どの音から始めるか(中心の音)だけが違う(Wikipedia「Mode (music)」)。
  イオニア(ド)、ドリア(レ)、フリギア(ミ)、リディア(ファ)、ミクソリディア(ソ)、エオリア(ラ)、ロクリア(シ)
半音(ミ-ファ、シ-ド)の場所が、中心の音から数えて何段目に来るかで、性格が変わる。

ex01-白鍵の7つの旋法: 7段の図。各段で、中心の音から1オクターブ上までの白鍵を並べ、半音の所に印を付ける
ex02-7つの旋法の音: 各旋法を、中心の音を低く鳴らし続けたまま、上がって下がる。旋法の間に1秒の無音
  (中心の音を鳴らし続けないと、どれも同じ白鍵の並びに聞こえやすい。#197 からの決まり)

使い方: python s2_1_modes.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

NAMES = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
SEMI = [0, 2, 4, 5, 7, 9, 11]
MODES = [("イオニア", "ド"), ("ドリア", "レ"), ("フリギア", "ミ"), ("リディア", "ファ"),
         ("ミクソリディア", "ソ"), ("エオリア", "ラ"), ("ロクリア", "シ")]

fig, ax = plt.subplots(figsize=(14, 8))
for row, (mode, start) in enumerate(MODES):
    y = 6 - row
    i0 = NAMES.index(start)
    for k in range(8):
        x = k * 1.0
        name = NAMES[(i0 + k) % 7]
        col = "#ffe4b5" if k in (0, 7) else "white"
        ax.add_patch(Rectangle((x, y - 0.35), 0.9, 0.7, facecolor=col, edgecolor="#333"))
        ax.text(x + 0.45, y, name, ha="center", va="center", fontsize=12)
        if k < 7:
            a = SEMI[(i0 + k) % 7] + (12 if i0 + k >= 7 else 0)
            b = SEMI[(i0 + k + 1) % 7] + (12 if i0 + k + 1 >= 7 else 0)
            step = b - a
            if step == 1:
                ax.text(x + 0.95, y + 0.47, "半音", ha="center", fontsize=9, color="#d00000")
                ax.plot([x + 0.9, x + 1.0], [y + 0.38, y + 0.38], color="#d00000", lw=3)
    ax.text(-0.2, y, f"{mode}\n({start}から)", ha="right", va="center", fontsize=11)
ax.text(0.45, 7.0, "中心の音", ha="center", fontsize=10, color="#b05a00")
ax.set_xlim(-2.6, 8.2)
ax.set_ylim(-0.7, 7.4)
ax.axis("off")
ax.set_title("教会旋法: 同じ白鍵の7音を、どの音から始めるかで7つの旋法になる。赤い印は半音(ミとファ、シとド)の場所", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex01-白鍵の7つの旋法.png", dpi=120)

# 音: 中心の音を1オクターブ下で鳴らし続け、その上で旋法を上がって下がる(平均律、ド4 = 261.63Hz)
C4 = 261.63
f = lambda semi: C4 * 2 ** (semi / 12)


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    env = np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)
    return amp * y * env


parts = []
NOTE = 0.45
for mode, start in MODES:
    i0 = NAMES.index(start)
    semis = [SEMI[(i0 + k) % 7] + 12 * ((i0 + k) // 7) for k in range(8)]
    seq = semis + semis[-2::-1]
    mel = np.concatenate([tone(f(s), NOTE) for s in seq])
    drone = tone(f(semis[0] - 12), len(mel) / RATE, 0.6)
    parts += [mel + drone, np.zeros(RATE)]
y = np.concatenate(parts)
wav = f"{out}/ex02-7つの旋法の音.wav"
_save(wav, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print("ok")
