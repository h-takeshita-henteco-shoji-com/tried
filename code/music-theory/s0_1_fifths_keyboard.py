"""段階0-1(#190): 5度を積む順番を鍵盤に書き込み、白鍵と黒鍵の成り立ちを見せる。

ファから5度ずつ積むと ファ・ド・ソ・レ・ラ・ミ・シ(1〜7番目)で白鍵7つがそろう。
並べ直すと、ミ-ファとシ-ドの間だけが半音になる。
さらに積むと ファ♯・ド♯・ソ♯・レ♯・ラ♯(8〜12番目)で、全音の間を埋める黒鍵5つになる。
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
WHITE = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
WHITE_ORDER = {"ファ": 1, "ド": 2, "ソ": 3, "レ": 4, "ラ": 5, "ミ": 6, "シ": 7}
BLACK = [(0, "ド♯", 9), (1, "レ♯", 11), (3, "ファ♯", 8), (4, "ソ♯", 10), (5, "ラ♯", 12)]
BLUE, RED = "#1f5fbf", "#d00000"

fig, ax = plt.subplots(figsize=(8.5, 5.4))
for i, name in enumerate(WHITE):
    ax.add_patch(Rectangle((i, 0), 1, 4, facecolor="white", edgecolor="black", lw=1.2))
    ax.text(i + 0.5, 0.35, name, ha="center", fontsize=12)
    ax.add_patch(plt.Circle((i + 0.5, 1.1), 0.3, color=BLUE))
    ax.text(i + 0.5, 1.1, str(WHITE_ORDER[name]), ha="center", va="center", fontsize=12, color="white", fontweight="bold")
for i, name, order in BLACK:
    ax.add_patch(Rectangle((i + 0.68, 1.6), 0.64, 2.4, facecolor="black"))
    ax.add_patch(plt.Circle((i + 1.0, 2.2), 0.27, color=RED))
    ax.text(i + 1.0, 2.2, str(order), ha="center", va="center", fontsize=11, color="white", fontweight="bold")
    ax.text(i + 1.0, 3.55, name, ha="center", fontsize=9, color="white")
ax.text(3.5, -0.6, "青:ファから5度ずつ積んだ1〜7番目 → 白鍵。並べるとミ-ファ、シ-ドだけが半音", ha="center", fontsize=11, color=BLUE)
ax.text(3.5, -1.2, "赤:さらに積んだ8〜12番目 → 全音の間に入る黒鍵", ha="center", fontsize=11, color=RED)
ax.set_xlim(-0.3, 7.3)
ax.set_ylim(-1.6, 4.4)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("5度を積む順番で、白鍵と黒鍵ができる", fontsize=14)
fig.savefig(f"{out}/ex21-5度を積むと鍵盤になる.png", dpi=200, bbox_inches="tight")
print("ok")
