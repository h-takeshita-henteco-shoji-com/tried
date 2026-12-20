"""段階1-2(#197): 純正律と平均律が、各音の周波数をどう決めるかを図にする。

純正律: ドミソ、ファラド、ソシレの3つの和音を、どれも周波数の比 4:5:6 にする。
  ミ ＝ ド×5/4、ソ ＝ ド×3/2、ファ ＝ ド×4/3、ラ ＝ ファ×5/4 ＝ 5/3、シ ＝ ソ×5/4 ＝ 15/8、レ ＝ ソ×3/2÷2 ＝ 9/8
平均律: 1オクターブを12段に分け、1段ごとに周波数に 2^(1/12)(約1.0595)を掛ける。12段でちょうど2倍になる。

ex13-純正律と平均律の決め方: 上下2段の図

使い方: python s1_2_just_equal.py <出力フォルダ>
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
C4 = 261.63
GREEN, ORANGE, BLUE, PURPLE = "#2a8a3a", "#e07b00", "#1f5fbf", "#7a3fbf"
NAMES = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド", "レ"]

fig, axes = plt.subplots(2, 1, figsize=(13, 11), gridspec_kw={"height_ratios": [1.15, 1]})

# 上: 純正律(3つの和音を1段ずつ)
ax = axes[0]
CH = [("和音1 ドミソ", [(0, "ド", "1"), (2, "ミ", "ド×5/4 ＝ 5/4"), (4, "ソ", "ド×3/2 ＝ 3/2")], GREEN),
      ("和音2 ファラド", [(3, "ファ", "4/3"), (5, "ラ", "ファ×5/4 ＝ 5/3"), (7, "ド(上)", "ファ×3/2 ＝ 2")], ORANGE),
      ("和音3 ソシレ", [(4, "ソ", "3/2"), (6, "シ", "ソ×5/4 ＝ 15/8"), (8, "レ(上)", "ソ×3/2＝9/4")], PURPLE)]
for row, (title, notes, col) in enumerate(CH):
    y = (2 - row) * 2.2
    for i, n in enumerate(NAMES):
        on = any(k == i for k, _, _ in notes)
        ax.add_patch(Rectangle((i, y), 1, 1.2, facecolor=col if on else "white", alpha=0.35 if on else 1, edgecolor="black"))
        ax.text(i + 0.5, y + 0.15, n + ("(上)" if i >= 7 else ""), ha="center", fontsize=9)
    ax.text(-0.2, y + 0.6, title, ha="right", va="center", fontsize=11, color=col)
    for k, n, f in notes:
        ax.text(k + 0.5, y + 0.55, f, ha="center", fontsize=8.5, color="black")
    ax.text(9.2, y + 0.6, "周波数の比 4 : 5 : 6", fontsize=10, color=col, va="center")
ax.text(4.5, -0.9, "上のレ 9/4 は ÷2 してレ 9/8 にする。ファの 4/3 は、ドから5度下(×2/3)の音を1オクターブ上げた音",
        ha="center", fontsize=10)
ax.text(4.5, -1.6, "純正律の音階: ド 1、レ 9/8、ミ 5/4、ファ 4/3、ソ 3/2、ラ 5/3、シ 15/8、ド 2", ha="center", fontsize=11, color=BLUE)
ax.set_xlim(-2.6, 11.5)
ax.set_ylim(-2.0, 6.0)
ax.axis("off")
ax.set_title("1. 純正律: 3つの和音(ドミソ・ファラド・ソシレ)が、どれも 4:5:6 でうなりなく響くように決める", loc="left", fontsize=12)

# 下: 平均律
ax = axes[1]
r = 2 ** (1 / 12)
labels = ["ド", "", "レ", "", "ミ", "ファ", "", "ソ", "", "ラ", "", "シ", "ド"]
for k in range(13):
    ax.add_patch(Rectangle((k, 0), 1, 1 + k * 0.45, facecolor="white" if labels[k] else "#d9d9d9", edgecolor="#555555"))
    ax.text(k + 0.5, 1 + k * 0.45 + 0.1, f"{labels[k] or '♯/♭'}\n{C4 * r ** k:.0f}Hz", ha="center", va="bottom", fontsize=8.5)
    if k:
        ax.text(k + 0.05, 0.3, "×1.0595", fontsize=7, color=PURPLE, rotation=90)
ax.text(0.2, 6.6, "1段のぼるごとに、周波数に 2^(1/12) ≒ 1.0595 を掛ける\n12段のぼると、1.0595 を12回掛けて、ちょうど2倍(1オクターブ)になる",
        fontsize=11, va="top")
ax.set_xlim(-0.3, 13.5)
ax.set_ylim(0, 7.6)
ax.axis("off")
ax.set_title("2. 平均律: 1オクターブを、比の等しい12段に分ける", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex13-純正律と平均律の決め方.png", dpi=120)
print("ok")
