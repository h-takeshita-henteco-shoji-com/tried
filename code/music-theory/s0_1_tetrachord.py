"""段階0-1(#190): なぜ半音が生まれるのかを、音程の長さ(セント)の図で見せる。

純正な全音(9:8)は約204セント、純正な4度(4:3)は約498セント、オクターブ(2:1)は1200セント。
1. 4度に全音を2つ入れると、約90セントの余りが出る。これがミ-ファの半音
2. オクターブ = 4度 + 全音 + 4度。半音が2か所(ミ-ファ、シ-ド)になる
3. 全音を6つ並べると約1223.5セントで、オクターブを約23.5セント(ピタゴラス・コンマ)通り越す
"""
import math
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
cent = lambda r: 1200 * math.log2(r)
W, F4 = cent(9 / 8), cent(4 / 3)
H = F4 - 2 * W
BLUE, RED, GRAY = "#1f5fbf", "#d00000", "#999999"


def bar(ax, y, segs):
    x = 0
    for length, label, color in segs:
        ax.barh(y, length, left=x, height=0.55, color=color, edgecolor="white", lw=2)
        ax.text(x + length / 2, y, label, ha="center", va="center", color="white", fontsize=10)
        x += length
    return x


fig, ax = plt.subplots(figsize=(11, 4.6))
w = lambda a, b: (W, f"{a}→{b}\n全音", BLUE)
h = lambda a, b: (H, f"{a}→{b}\n半音", RED)
bar(ax, 3, [(F4, "ド→ファ 4度(4:3) 498", GRAY)])
bar(ax, 2, [w("ド", "レ"), w("レ", "ミ"), h("ミ", "ファ")])
bar(ax, 1, [w("ド", "レ"), w("レ", "ミ"), h("ミ", "ファ"), w("ファ", "ソ"), w("ソ", "ラ"), w("ラ", "シ"), h("シ", "ド")])
end = bar(ax, 0, [(W, "全音", BLUE)] * 6)
for x in (F4, 1200):
    ax.axvline(x, color="black", lw=1, ls="--")
ax.text(F4, 3.55, "4度", ha="center", fontsize=11)
ax.text(1200, 3.55, "オクターブ(2:1)", ha="center", fontsize=11)
ax.annotate(f"{end - 1200:.0f}セント通り越す", xy=(1200, -0.35), xytext=(1010, -0.75), fontsize=11, color=RED,
            arrowprops=dict(arrowstyle="->", color=RED))
ax.set_yticks([3, 2, 1, 0])
ax.set_yticklabels(["4度", "4度の中身", "オクターブの中身", "全音だけで6つ"], fontsize=11)
ax.set_xlim(0, 1300)
ax.set_ylim(-1.0, 3.9)
ax.set_xlabel("音程の幅(セント。半音=約100)")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title(f"4度に全音(204)を2つ入れると、{H:.0f}の余りが出る。これが半音", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex24-なぜ半音が生まれるか.png", dpi=200)
print("ok")
