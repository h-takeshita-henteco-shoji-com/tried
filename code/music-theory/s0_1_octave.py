"""段階0-1(#190): なぜ周波数が2倍だと同じ音に聞こえるのか。

ex30 図(左): 倍音の並び。上のド(2倍)の倍音は、すべてドの倍音と重なる。ソ(1.5倍)は一部だけ重なる
ex30 図(右): 波の形。ドと上のドを重ねた波は、ドと同じ周期でくり返す
ex30 音: ド → 上のド → 2つ同時(ちょうど2倍) → 2つ同時(2.06倍、少しずらす)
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
C4 = 261.63
BLUE, ORANGE, GREEN, RED, GRAY = "#1f5fbf", "#e07b00", "#2a9d3a", "#d00000", "#888888"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.1, 1]})

# 左: 倍音の並び
low = [C4 * k for k in range(1, 9)]
rows = [("ド(元の音)", 1.0, BLUE), ("上のド(2倍)", 2.0, ORANGE), ("ソ(1.5倍)", 1.5, GREEN)]
for i, (name, ratio, color) in enumerate(rows):
    y = 2 - i
    ax1.text(-60, y, name, ha="right", va="center", fontsize=12, color=color)
    for k in range(1, 9):
        f = C4 * ratio * k
        if f > C4 * 8.2:
            break
        hit = i > 0 and any(abs(f - g) < 1 for g in low)
        ax1.plot([f, f], [y - 0.3, y + 0.3], color=color, lw=3)
        if i > 0:
            ax1.plot(f, y + 0.42, "o" if hit else "x", color=color if hit else RED, ms=8, mew=2)
for g in low:
    ax1.axvline(g, color=BLUE, lw=0.6, ls=":", alpha=0.6)
ax1.set_xlim(-650, C4 * 8.4)
ax1.set_ylim(-0.7, 2.8)
ax1.set_yticks([])
ax1.set_xticks([0, 500, 1000, 1500, 2000])
ax1.set_xlabel("周波数(Hz)")
for s in ("top", "right", "left"):
    ax1.spines[s].set_visible(False)
ax1.set_title("倍音(2倍、3倍…の音)の並び。○はドの倍音と重なる、×は重ならない", fontsize=11)

# 右: 波の形
t = np.linspace(0, 3 / C4, 1200)
w1 = np.sin(2 * np.pi * C4 * t)
w2 = np.sin(2 * np.pi * 2 * C4 * t)
ms = t * 1000
ax2.plot(ms, w1 + 4.5, color=BLUE)
ax2.plot(ms, w2 + 2.2, color=ORANGE)
ax2.plot(ms, (w1 + w2) * 0.6 - 0.6, color="black")
for k in range(4):
    ax2.axvline(k / C4 * 1000, color=GRAY, lw=0.8, ls="--")
ax2.text(-0.3, 4.5, "ド(元の音)", ha="right", va="center", fontsize=12, color=BLUE)
ax2.text(-0.3, 2.2, "上のド", ha="right", va="center", fontsize=12, color=ORANGE)
ax2.text(-0.3, -0.6, "重ねた音", ha="right", va="center", fontsize=12)
ax2.set_yticks([])
ax2.set_xlim(-3.2, 12)
ax2.set_xticks([0, 2, 4, 6, 8, 10])
ax2.set_xlabel("時間(ミリ秒)。点線はドの1周期(約3.8ミリ秒)ごと")
for s in ("top", "right", "left"):
    ax2.spines[s].set_visible(False)
ax2.set_title("重ねた音も、ドと同じ周期でくり返す", fontsize=11)

fig.suptitle("周波数が2倍の音は、ドの「中」にほぼ収まる", fontsize=14)
fig.tight_layout()
fig.savefig(f"{out}/ex30-オクターブが同じに聞こえる理由.png", dpi=200)

notes = [
    (C4, 1.8), ([], 0.4),
    (2 * C4, 1.8), ([], 0.4),
    ([C4, 2 * C4], 2.5), ([], 0.6),
    ([C4, 2.06 * C4], 2.5),
]
write_wav(f"{out}/ex30-オクターブとずらした音.wav", notes)
print("ok")
