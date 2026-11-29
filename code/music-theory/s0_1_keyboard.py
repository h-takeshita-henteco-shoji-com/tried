"""段階0-1(#190): 鍵盤の図で、全音と半音を見せる。

白鍵どうしの間に黒鍵があれば全音(半音2つ)、なければ半音。
ミ-ファとシ-ドの間だけ黒鍵がないので、そこが半音になる。
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"

WHITE = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"]
BLACK_AFTER = {0, 1, 3, 4, 5}  # この白鍵の右に黒鍵がある(ド・レ・ファ・ソ・ラ)
RED = "#d00000"

fig, ax = plt.subplots(figsize=(8, 4.2))
for i, name in enumerate(WHITE):
    ax.add_patch(Rectangle((i, 0), 1, 4, facecolor="white", edgecolor="black", lw=1.2))
    ax.text(i + 0.5, 0.35, name, ha="center", va="center", fontsize=14)
for i in BLACK_AFTER:
    ax.add_patch(Rectangle((i + 0.68, 1.5), 0.64, 2.5, facecolor="black"))

# 隣り合う白鍵の間を弧でつなぎ、全音か半音かを書く
for i in range(7):
    half = i not in BLACK_AFTER
    color = RED if half else "#555555"
    ax.add_patch(FancyArrowPatch((i + 0.5, -0.15), (i + 1.5, -0.15),
                                 connectionstyle="arc3,rad=0.5", arrowstyle="-",
                                 color=color, lw=2 if half else 1.2))
    ax.text(i + 1, -0.75, "半音" if half else "全音", ha="center", va="center",
            fontsize=12, color=color, fontweight="bold" if half else "normal")

ax.set_xlim(-0.2, 8.2)
ax.set_ylim(-1.2, 4.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("白鍵の間に黒鍵がなければ半音(ミとファ、シとド)", fontsize=14)
fig.savefig(f"{out}/ex11-鍵盤の全音と半音.png", dpi=200, bbox_inches="tight")
print(f"{out}/ex11-鍵盤の全音と半音.png")
