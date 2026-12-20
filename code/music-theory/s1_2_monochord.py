"""段階1-2(#197): 一本の弦(モノコード)の長さで、オクターブ・5度・4度と、ピタゴラス音律のレを描く。

弦の長さと周波数は反比例する(長さを 2/3 にすると周波数は 3/2 倍)。
  上: 弦の全長(ド)、3/4(ファ、4度上)、2/3(ソ、5度上)、1/2(上のド、オクターブ上)
  下: レの作り方。2/3 → さらに 2/3(合わせて 4/9。上のドより短い)→ 2倍にのばして 8/9(周波数は 9/8)

ex10-弦の長さで見る: 上下2段の図

使い方: python s1_2_monochord.py <出力フォルダ>
"""
import sys
from fractions import Fraction as Fr

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, ORANGE, RED, GRAY = "#1f5fbf", "#e07b00", "#d00000", "#999999"
C4 = 261.63


def string(ax, y, length, label, col, note=""):
    ax.plot([0, 1], [y, y], color="#dddddd", lw=3, solid_capstyle="butt")  # 弦の全長(鳴らない部分も薄く)
    ax.plot([0, float(length)], [y, y], color=col, lw=5, solid_capstyle="butt")  # 鳴る部分
    ax.plot([0, 0], [y - 0.18, y + 0.18], color="black", lw=3)  # 左の留め具
    ax.plot([float(length)] * 2, [y - 0.22, y + 0.22], color="black", lw=2)  # こま(弦を押さえる位置)
    ax.text(-0.02, y, label, ha="right", va="center", fontsize=11)
    ax.text(float(length) + 0.015, y + 0.22, note, ha="left", va="center", fontsize=10, color=col)


fig, axes = plt.subplots(2, 1, figsize=(12, 9), gridspec_kw={"height_ratios": [1, 1.1]})
ax = axes[0]
rows = [(Fr(1), "ド(全長)", GRAY), (Fr(3, 4), "ファ(4度上)", "#2a8a3a"), (Fr(2, 3), "ソ(5度上)", ORANGE), (Fr(1, 2), "上のド(オクターブ上)", BLUE)]
for i, (L, name, col) in enumerate(rows):
    y = 3 - i
    f = C4 / float(L)
    string(ax, y, L, name, col, f"長さ {L.numerator}/{L.denominator if L.denominator > 1 else 1} → 周波数 ×{(1 / L).numerator}/{(1 / L).denominator}  ({f:.0f}Hz)" if L != 1 else f"長さ 1 → {f:.0f}Hz")
ax.set_xlim(-0.35, 1.45)
ax.set_ylim(-0.6, 3.6)
ax.axis("off")
ax.set_title("1. 弦を短くすると高くなる。長さを 2/3 にすると5度上、1/2 にするとオクターブ上(色の部分が鳴る)", loc="left", fontsize=12)

ax = axes[1]
steps = [(Fr(1), "1. ド(全長)", GRAY, "長さ 1"),
         (Fr(2, 3), "2. 2/3 にする", ORANGE, "長さ 2/3 → ソ(×3/2)"),
         (Fr(4, 9), "3. さらに 2/3 にする", ORANGE, "長さ 2/3×2/3 ＝ 4/9 → 上のレ(×9/4)。上のド(1/2)より短い"),
         (Fr(8, 9), "4. 2倍にのばす", BLUE, "長さ 4/9×2 ＝ 8/9 → レ(×9/8、294Hz)")]
for i, (L, name, col, note) in enumerate(steps):
    string(ax, 3 - i, L, name, col, note)
ax.axvline(0.5, ymin=0.05, ymax=0.95, color=BLUE, ls=":", lw=1)
ax.text(0.5, 3.45, "上のドの位置(1/2)", ha="center", fontsize=9, color=BLUE)
ax.set_xlim(-0.35, 1.45)
ax.set_ylim(-0.6, 3.7)
ax.axis("off")
ax.set_title("2. レの作り方: 弦の長さを 2/3 に2回してから、2倍にのばす(周波数では ×3/2、×3/2、÷2)", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex10-弦の長さで見る.png", dpi=120)
print("ok")
