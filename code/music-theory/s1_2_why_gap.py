"""段階1-2(#197): ピタゴラス音律でずれが出る理由を、セントの数直線で見る。

完全5度(3/2)は 701.955セント、オクターブ(2/1)は 1200セント。
  上: 5度を12回(8423.5セント)と、7オクターブ(8400セント)。差がピタゴラス・コンマ 23.5セント
  中: 5度を4回のぼって2オクターブ下りたミ(407.8セント)と、純正のミ 5/4(386.3セント)、平均律のミ(400セント)。
      81/64 と 5/4 の差がシントニック・コンマ 81/80(21.5セント)
  下: 平均律は、5度を 700セント(2^(7/12))にして、12回でちょうど7オクターブ(8400セント)にする

ex08-ずれが出る理由: 3段の図

使い方: python s1_2_why_gap.py <出力フォルダ>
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
F5 = 1200 * math.log2(1.5)
BLUE, ORANGE, RED, GREEN = "#1f5fbf", "#e07b00", "#d00000", "#2a8a3a"

fig, axes = plt.subplots(3, 1, figsize=(12, 9))

ax = axes[0]
for k in range(12):
    ax.barh(1, F5, left=k * F5, color=ORANGE if k % 2 else "#f2b56b", edgecolor="white", height=0.5)
for k in range(7):
    ax.barh(0, 1200, left=k * 1200, color=BLUE if k % 2 else "#7fa6e0", edgecolor="white", height=0.5)
ax.text(-150, 1, "5度×12回", ha="right", va="center", fontsize=11)
ax.text(-150, 0, "オクターブ×7回", ha="right", va="center", fontsize=11)
ax.annotate(f"差 {12 * F5 - 8400:.1f}セント\n(ピタゴラス・コンマ)", xy=(8400, 0.5), xytext=(7300, 1.55),
            fontsize=11, color=RED, arrowprops=dict(arrowstyle="->", color=RED))
ax.axvline(8400, color=RED, lw=1, ls=":")
ax.set_xlim(-2200, 8800)
ax.set_ylim(-0.6, 2.1)
ax.set_yticks([])
ax.set_xlabel("セント")
ax.set_title(f"1. 5度(3/2 ＝ {F5:.1f}セント)を12回 と 7オクターブ は、ぴったり重ならない", loc="left", fontsize=12)

ax = axes[1]
e_p = 4 * F5 - 2400
e_j = 1200 * math.log2(5 / 4)
for x, col in [(e_p, ORANGE), (400, BLUE), (e_j, GREEN)]:
    ax.plot([x, x], [0, 1], color=col, lw=3)
ax.text(e_p + 0.5, 0.85, f"ピタゴラス音律のミ 81/64\n{e_p:.1f}セント", fontsize=11, color=ORANGE)
ax.text(400 + 0.5, 0.45, "平均律のミ\n400セント", fontsize=11, color=BLUE)
ax.text(e_j - 0.5, 0.85, f"純正のミ 5/4\n{e_j:.1f}セント", fontsize=11, color=GREEN, ha="right")
ax.annotate("", xy=(e_p, 0.15), xytext=(e_j, 0.15), arrowprops=dict(arrowstyle="<->", color=RED))
ax.text((e_p + e_j) / 2, 0.18, f"差 {e_p - e_j:.1f}セント(81/80、シントニック・コンマ)", ha="center", va="bottom", fontsize=10, color=RED)
ax.text(372, 1.25, f"ピタゴラス音律のミ ＝ 5度×4回({4 * F5:.1f}) − 2オクターブ(2400) ＝ {e_p:.1f}セント", fontsize=11)
ax.set_xlim(370, 425)
ax.set_ylim(0, 1.5)
ax.set_yticks([])
ax.set_xlabel("ドからの高さ(セント)。この段だけ拡大している")
ax.set_title("2. 5度を4回のぼって2オクターブ下りたミは、純正のミ(5/4)より高い", loc="left", fontsize=12)

ax = axes[2]
for k in range(12):
    ax.barh(1, 700, left=k * 700, color="#9e6bd6" if k % 2 else "#c9a8ee", edgecolor="white", height=0.5)
for k in range(7):
    ax.barh(0, 1200, left=k * 1200, color=BLUE if k % 2 else "#7fa6e0", edgecolor="white", height=0.5)
ax.text(-150, 1, "平均律の5度\n(700セント)×12回", ha="right", va="center", fontsize=11)
ax.text(-150, 0, "オクターブ×7回", ha="right", va="center", fontsize=11)
ax.axvline(8400, color=GREEN, lw=1.5)
ax.text(8450, 1.6, "ちょうど重なる", color=GREEN, fontsize=11)
ax.set_xlim(-2200, 9500)
ax.set_ylim(-0.6, 2.1)
ax.set_yticks([])
ax.set_xlabel("セント")
ax.set_title("3. 平均律は、5度を約2セント狭くして、ずれを12個の5度に分ける", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex08-ずれが出る理由.png", dpi=120)
print("ok")
