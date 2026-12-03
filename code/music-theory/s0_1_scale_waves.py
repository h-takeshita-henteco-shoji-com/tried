"""段階0-1(#190): ドレミファソラシドの波を、同じ時間の幅で並べる。

12平均律(ラ=440Hz)。波の形を見やすくするため、倍音のない純粋な波(サイン波)で描く。
同じ10ミリ秒の中で、高い音ほど波の山が多い。上のドはドのちょうど2倍の山がある。
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

from tone import write_wav

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
A4 = 440.0
NOTES = [("ド", -9), ("レ", -7), ("ミ", -5), ("ファ", -4), ("ソ", -2), ("ラ", 0), ("シ", 2), ("上のド", 3)]
WINDOW = 0.010  # 10ミリ秒
BLUE, RED, GRAY = "#1f5fbf", "#d00000", "#666666"

t = np.linspace(0, WINDOW, 3000)
fig, ax = plt.subplots(figsize=(12, 9))
freqs = []
for i, (name, n) in enumerate(NOTES):
    f = A4 * 2 ** (n / 12)
    freqs.append(f)
    y = (len(NOTES) - 1 - i) * 2.4
    color = RED if name in ("ド", "上のド") else BLUE
    ax.plot(t * 1000, np.sin(2 * np.pi * f * t) + y, color=color, lw=1.6)
    ax.text(-0.25, y, name, ha="right", va="center", fontsize=14, color=color)
    ax.text(10.25, y + 0.35, f"{f:.1f}Hz", ha="left", va="center", fontsize=11)
    ax.text(10.25, y - 0.4, f"10ミリ秒に{f * WINDOW:.2f}回", ha="left", va="center", fontsize=9.5, color=GRAY)
for ms in np.arange(0, 10.01, 0.5):  # 0.5ミリ秒ごとの細い線
    ax.axvline(ms, color="#cccccc", lw=0.6, zorder=0)
period = 1000 / freqs[0]  # ドの1周期(ミリ秒)
for k in range(int(10 / period) + 1):
    ax.axvline(k * period, color=RED, lw=1.2, ls="--", zorder=0)
    ax.text(k * period, 18.9, f"ドの{k}周期" if k else "0", ha="center", fontsize=9.5, color=RED)
ax.set_xlim(-1.6, 12.6)
ax.set_ylim(-1.6, 19.6)
ax.set_xticks(range(0, 11, 2))
ax.set_xlabel("時間(ミリ秒)")
ax.set_yticks([])
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title("ドレミファソラシドの波(12平均律、ラ=440Hz)。赤の点線はドの1周期(3.82ミリ秒)ごと、灰色の線は0.5ミリ秒ごと", fontsize=12, pad=14)
fig.tight_layout()
fig.savefig(f"{out}/ex31-ドレミの波を並べる.png", dpi=200)

write_wav(f"{out}/ex31-ドレミファソラシド.wav", [(f, 0.6) for f in freqs])
print([round(f, 1) for f in freqs])
