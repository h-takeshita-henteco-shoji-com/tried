"""段階1-2(#197): 音程の「何度」と「完全・長・短・増・減」を、階段の絵で説明する。

階段の1段は半音1つ。ドから上のドまで12段。白い段は音名(ド レ ミ ファ ソ ラ シ)、灰色の段は♯や♭の付く音。
ミとファ、シとドの間は半音1つ(1段)、ほかの音名どうしの間は半音2つ(2段)。
  上: 「5度」は、音名の段をいくつ数えるか(ド→ソは ド レ ミ ファ ソ で5つ)
  下: 同じ5度でも段の数(半音の数)が違う。減5度 6段、完全5度 7段、増5度 8段。3度は短3度 3段、長3度 4段

ex01-音程の階段: 上下2段の図

使い方: python s1_2_interval_stairs.py <出力フォルダ>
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

NAMES = ["ド", "ド♯\nレ♭", "レ", "レ♯\nミ♭", "ミ", "ファ", "ファ♯\nソ♭", "ソ", "ソ♯\nラ♭", "ラ", "ラ♯\nシ♭", "シ", "ド"]
WHITE = {0, 2, 4, 5, 7, 9, 11, 12}
BLUE, ORANGE, RED, GREEN = "#1f5fbf", "#e07b00", "#d00000", "#2a8a3a"


def stairs(ax, highlight=()):
    for i in range(13):
        face = "white" if i in WHITE else "#d9d9d9"
        edge = BLUE if i in highlight else "#555555"
        ax.add_patch(Rectangle((i, 0), 1, i + 1, facecolor=face, edgecolor=edge, lw=2.5 if i in highlight else 1))
        ax.text(i + 0.5, i + 1.25, NAMES[i], ha="center", va="bottom", fontsize=10 if i in WHITE else 8,
                color="black" if i in WHITE else "#666666")
    ax.set_xlim(-0.5, 13.5)
    ax.set_ylim(-1.5, 16.5)
    ax.axis("off")


fig, axes = plt.subplots(2, 1, figsize=(12, 11))

# 上: 何度か(音名の数)
ax = axes[0]
stairs(ax, highlight={0, 2, 4, 5, 7})
for n, i in enumerate([0, 2, 4, 5, 7], 1):
    ax.text(i + 0.5, -1.2, f"{n}", ha="center", va="bottom", fontsize=16, color=BLUE, fontweight="bold")
ax.text(4.5, 14.8, "「5度」＝ 白い段(音名)を、両端を含めていくつ数えるか\nド → ソ は ド・レ・ミ・ファ・ソ の5つなので5度", ha="center", fontsize=13)
ax.annotate("", xy=(5.5, 8.0), xytext=(4.5, 8.0), arrowprops=dict(arrowstyle="<->", color=RED))
ax.text(5.0, 8.3, "ミ→ファは1段(半音)", ha="center", fontsize=9, color=RED)
ax.annotate("", xy=(2.5, 5.0), xytext=(0.5, 5.0), arrowprops=dict(arrowstyle="<->", color=GREEN))
ax.text(1.5, 5.3, "ド→レは2段(全音)", ha="center", fontsize=9, color=GREEN)
ax.set_title("1. 何度か ＝ 音名をいくつ数えるか", loc="left", fontsize=14)

# 下: 種類(段の数)
ax = axes[1]
stairs(ax)
rows = [(6, "減5度  6段(ド→ソ♭)", ORANGE, 15.6), (7, "完全5度  7段(ド→ソ)", BLUE, 14.4), (8, "増5度  8段(ド→ソ♯)", RED, 13.2),
        (3, "短3度  3段(ド→ミ♭)", GREEN, 10.4), (4, "長3度  4段(ド→ミ)", "#7a3fbf", 9.2)]
for k, label, col, y in rows:
    ax.add_patch(FancyArrowPatch((0.5, y), (k + 0.5, y), arrowstyle="-|>", mutation_scale=15, color=col, lw=2))
    ax.text(k + 0.8, y, label, va="center", fontsize=11, color=col)
    ax.plot([k + 0.5, k + 0.5], [k + 2.3, y - 0.3], ls=":", color=col, lw=1.5)  # のぼった先の段へ点線を下ろす
ax.text(0.0, 4.8, "1段 ＝ 半音1つ\n12段で1オクターブ\n矢印は、ドから何段のぼるか", ha="left", fontsize=11)
ax.set_title("2. 種類 ＝ 同じ「何度」でも、のぼる段の数(半音の数)が違う", loc="left", fontsize=14)
fig.text(0.5, 0.02, "1度・4度・5度・8度は「完全」、2度・3度・6度・7度は「長」「短」で呼ぶ。完全より1段広いと「増」、1段狭いと「減」",
         ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex01-音程の階段.png", dpi=120)
print("ok")
