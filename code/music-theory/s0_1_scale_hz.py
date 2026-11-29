"""段階0-1(#190): 純正な全音(9:8)と4度(4:3)で作った音階を、周波数(Hz)で並べる。

ド=261.63Hz から、全音は1.125倍、半音(4度の余り)は約1.0535倍。
1. 長音階: ミ→ファとシ→ドだけが1.0535倍
2. ファ♯にした音階(リディア旋法): ファ♯は372.5Hz で、ドの4/3(348.8Hz)から外れる
3. 全音だけで6つ: 最後が530.4Hz で、ドの2倍(523.3Hz)を通り越す
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C = 261.63
WT, HT = 9 / 8, (4 / 3) / (9 / 8) ** 2
BLUE, RED, GRAY = "#1f5fbf", "#d00000", "#888888"

ROWS = [
    ("長音階", ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"], [WT, WT, HT, WT, WT, WT, HT]),
    ("ファ♯にした音階", ["ド", "レ", "ミ", "ファ♯", "ソ", "ラ", "シ", "ド"], [WT, WT, WT, HT, WT, WT, HT]),
    ("全音だけで6つ", ["ド", "レ", "ミ", "ファ♯", "ソ♯", "ラ♯", "?"], [WT] * 6),
]
fig, ax = plt.subplots(figsize=(12, 5.2))
for row, (title, names, steps) in enumerate(ROWS):
    y = -row * 1.6
    f = C
    freqs = [f]
    for s in steps:
        f *= s
        freqs.append(f)
    for i, (n, fr) in enumerate(zip(names, freqs)):
        ax.plot(fr, y, "o", color="black", ms=6)
        ax.text(fr, y + 0.28, n, ha="center", fontsize=11)
        ax.text(fr, y - 0.38, f"{fr:.1f}", ha="center", fontsize=8.5, color=GRAY)
        if i > 0:
            half = abs(steps[i - 1] - HT) < 1e-9
            ax.text((freqs[i - 1] + fr) / 2, y + 0.62, f"×{steps[i - 1]:.4f}", ha="center", fontsize=8.5,
                    color=RED if half else BLUE)
    ax.text(240, y, title, ha="right", va="center", fontsize=12)
for x, label in [(C * 4 / 3, "ドの4/3倍(4度)\n348.8"), (2 * C, "ドの2倍(オクターブ)\n523.3")]:
    ax.axvline(x, color=GRAY, ls="--", lw=1)
    ax.text(x, 1.15, label, ha="center", fontsize=9.5, color=GRAY)
ax.set_xlim(170, 545)
ax.set_ylim(-4.0, 1.6)
ax.set_yticks([])
ax.set_xlabel("周波数(Hz)")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title("青:全音(×1.125)、赤:半音(×1.0535)。ファ♯は4度から外れ、全音6つはオクターブを通り越す", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex25-音階を周波数で見る.png", dpi=200)
print("ok")
