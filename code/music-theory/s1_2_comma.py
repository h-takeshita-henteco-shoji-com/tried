"""段階1-2(#197): 完全5度(3:2)を12回積み重ねても、元のドに戻らないずれ(ピタゴラス・コンマ)を聴く。

ド4(261.63Hz)から 3/2 を12回掛け、そのつど1オクターブ(ド4〜ド5)にたたむ。
12回目の音(シ♯)は、7オクターブ上のドの 3^12/2^19 = 531441/524288 ≒ 1.01364 倍で、約23.5セント高い。

ex05-ピタゴラス・コンマ: 次の3つを、間に0.8秒の無音を入れて鳴らす
  1. 12回の5度を1オクターブにたたんで順に(ド ソ レ ラ ミ シ ファ♯ ド♯ ソ♯ レ♯ ラ♯ ミ♯ シ♯、1音0.4秒)
  2. 元のド → 12回目のシ♯(1.2秒ずつ)
  3. 元のドとシ♯を同時に4秒(差 約3.6Hz のうなりが出る)
ex06-ピタゴラス・コンマの図: 円の1周を1オクターブとし、12回の5度の位置を描く。最後の点が元のドから少しはみ出す

使い方: python s1_2_comma.py <出力フォルダ>
"""
import math
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from tone import write_wav

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
NAMES = ["ド", "ソ", "レ", "ラ", "ミ", "シ", "ファ♯", "ド♯", "ソ♯", "レ♯", "ラ♯", "ミ♯", "シ♯"]


def fold(r):
    while r >= 2:
        r /= 2
    return r


ratios = [fold(1.5 ** k) for k in range(13)]
freqs = [C4 * r for r in ratios]
comma = 1200 * math.log2(ratios[12])
print(f"コンマ {comma:.2f} セント、うなり {freqs[12] - C4:.2f}Hz")
gap = ([], 0.8)
notes = [(f, 0.4) for f in freqs] + [gap, (C4, 1.2), (freqs[12], 1.2), gap, ([C4, freqs[12]], 4.0), ([], 0.5)]
wav = write_wav(f"{out}/ex05-ピタゴラス・コンマ.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

fig, axes = plt.subplots(1, 2, figsize=(13, 6.5), gridspec_kw={"width_ratios": [1.2, 1]})
ax = axes[0]
t = [i / 200 * 2 * math.pi for i in range(201)]
ax.plot([math.sin(a) for a in t], [math.cos(a) for a in t], color="#cccccc")
for k, r in enumerate(ratios):
    a = math.log2(r) * 2 * math.pi
    x, y = math.sin(a), math.cos(a)
    col = "#d00000" if k == 12 else "#1f5fbf"
    ax.plot(x, y, "o", color=col, ms=9 if k in (0, 12) else 7)
    rr = 1.18 if k != 12 else 1.38
    ax.text(x * rr, y * rr, f"{k}:{NAMES[k]}" if k else "0:ド", ha="center", va="center", fontsize=10, color=col)
ax.set_aspect("equal")
ax.set_xlim(-1.6, 1.6)
ax.set_ylim(-1.5, 1.6)
ax.axis("off")
ax.set_title("円の1周 ＝ 1オクターブ。番号は 3/2 を掛けた回数", fontsize=12)

ax = axes[1]
ax.barh([1, 0], [0, comma], color=["#1f5fbf", "#d00000"], height=0.5)
ax.plot([0, 0], [0.7, 1.3], color="#1f5fbf", lw=4)
ax.text(0.5, 1, "元のド(0セント)", va="center", fontsize=11, color="#1f5fbf")
ax.text(comma + 0.5, 0, f"12回目のシ♯\n+{comma:.1f}セント", va="center", fontsize=11, color="#d00000")
ax.set_xlim(-2, 40)
ax.set_ylim(-0.7, 1.7)
ax.set_yticks([])
ax.set_xlabel("元のドからのずれ(セント)。半音は100セント")
ax.set_title("ずれを拡大: ピタゴラス・コンマ 約23.5セント", fontsize=12)
fig.suptitle("完全5度(3:2)を12回積み重ねても、元のドに戻らない", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(f"{out}/ex06-ピタゴラス・コンマの図.png", dpi=120)
