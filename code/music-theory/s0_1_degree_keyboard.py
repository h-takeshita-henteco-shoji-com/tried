"""段階0-1(#190): 度と半音の数え方の違いを、鍵盤の図で見せる。

上: ド→ソ。度は音名(白鍵)を両端を含めて数えて5度。半音は鍵盤を1つずつ(黒鍵も含めて)進んだ数で7。
下: 同じ黒鍵でも、ミ♭と呼べばドから3度、レ♯と呼べば2度。度は鍵ではなく音名の文字で数える。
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
WHITE = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"]
BLACK_AFTER = [0, 1, 3, 4, 5]
BLUE, RED, ORANGE = "#1f5fbf", "#d00000", "#e07b00"


def keyboard(ax, white_fill=None, black_fill=None):
    white_fill = white_fill or {}
    black_fill = black_fill or {}
    for i, name in enumerate(WHITE):
        ax.add_patch(Rectangle((i, 0), 1, 4, facecolor=white_fill.get(i, "white"), edgecolor="black", lw=1.2))
        ax.text(i + 0.5, 0.35, name, ha="center", fontsize=12)
    for i in BLACK_AFTER:
        ax.add_patch(Rectangle((i + 0.68, 1.5), 0.64, 2.5, facecolor=black_fill.get(i, "black")))
    ax.set_xlim(-0.3, 8.3)
    ax.set_aspect("equal")
    ax.axis("off")


fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.5, 9.2))

# 上: ド→ソ
keyboard(a1, white_fill={i: "#dce8fb" for i in range(5)}, black_fill={i: "#555555" for i in (0, 1, 3)})
for n, i in enumerate(range(5), 1):  # 度: 白鍵を1から数える
    a1.text(i + 0.5, 1.0, f"{n}", ha="center", fontsize=15, color=BLUE, fontweight="bold")
# 半音: 鍵の中心の位置(白鍵と黒鍵を順に)
centers = [0.5, 1.0, 1.5, 2.0, 2.5, 3.5, 4.0, 4.5]
for k in range(7):
    x0, x1 = centers[k], centers[k + 1]
    a1.annotate("", xy=(x1, 4.35), xytext=(x0, 4.35), arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))
    a1.text((x0 + x1) / 2, 4.6, f"{k + 1}", ha="center", fontsize=11, color=RED)
a1.text(4.0, -0.6, "度=白鍵(音名)を両端を含めて数える → ド〜ソで5度", ha="center", fontsize=12, color=BLUE)
a1.text(4.0, 5.2, "半音=鍵盤を1つずつ進んだ回数(黒鍵も数える) → 7", ha="center", fontsize=12, color=RED)
a1.set_ylim(-1.0, 5.6)
a1.set_title("ド→ソ:5度、半音7つ(完全5度)", fontsize=14, pad=14)

# 下: 同じ黒鍵の2つの名前
keyboard(a2, white_fill={0: "#dce8fb"}, black_fill={1: ORANGE})
a2.text(2.0, 4.35, "同じ黒鍵", ha="center", fontsize=12, color=ORANGE)
a2.text(4.0, -0.7, "ミ♭と呼ぶ → ド・レ・ミで3度(短3度)", ha="center", fontsize=12, color=BLUE)
a2.text(4.0, -1.4, "レ♯と呼ぶ → ド・レで2度(増2度)", ha="center", fontsize=12, color=BLUE)
a2.text(4.0, -2.1, "どちらも、ドから半音3つ", ha="center", fontsize=12, color=RED)
a2.set_ylim(-2.6, 4.9)
a2.set_title("度は鍵盤の数ではなく、音名の文字で数える", fontsize=14, pad=10)

fig.tight_layout()
fig.savefig(f"{out}/ex20-度と半音の数え方.png", dpi=200, bbox_inches="tight")
print("ok")
