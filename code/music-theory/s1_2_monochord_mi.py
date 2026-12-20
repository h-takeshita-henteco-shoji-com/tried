"""段階1-2(#197): 古代の人がミの弦の長さを求めた手順を、1本の弦の絵で順に描く。

ドの弦の長さを 1 とする。操作A: 長さを 2/3 にする(5度上)。操作B: 長さを 2倍にする(1オクターブ下)。
  ド 1 →A ソ 2/3 →A 上のレ 4/9 →B レ 8/9 →A ラ 16/27 →A 上のミ 32/81 →B ミ 64/81
右に、同じ音の周波数の比(長さの分数を上下ひっくり返したもの)と周波数を書く。

ex11-弦の長さでミを求める: 7段の図

使い方: python s1_2_monochord_mi.py <出力フォルダ>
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
C4 = 261.63
ORANGE, RED, BLUE, GRAY = "#e07b00", "#d00000", "#1f5fbf", "#999999"
STEPS = [(Fr(1), "ド", None), (Fr(2, 3), "ソ", "A"), (Fr(4, 9), "上のレ", "A"), (Fr(8, 9), "レ", "B"),
         (Fr(16, 27), "ラ", "A"), (Fr(32, 81), "上のミ", "A"), (Fr(64, 81), "ミ", "B")]

fig, ax = plt.subplots(figsize=(13, 9))
n = len(STEPS)
for i, (L, name, op) in enumerate(STEPS):
    y = n - 1 - i
    last = i == n - 1
    col = BLUE if last else (GRAY if op is None else (ORANGE if op == "A" else RED))
    ax.plot([0, 1], [y, y], color="#e6e6e6", lw=3, solid_capstyle="butt")
    ax.plot([0, float(L)], [y, y], color=col, lw=6, solid_capstyle="butt")
    ax.plot([0, 0], [y - 0.2, y + 0.2], color="black", lw=3)
    ax.plot([float(L)] * 2, [y - 0.25, y + 0.25], color="black", lw=2)
    ax.text(float(L) / 2, y + 0.18, f"長さ {L.numerator}/{L.denominator}" if L != 1 else "長さ 1", ha="center", va="bottom", fontsize=11, color=col)
    ax.text(-0.03, y, f"{i + 1}. {name}", ha="right", va="center", fontsize=12, fontweight="bold" if last else None)
    if op == "A":
        ax.text(-0.03, y - 0.32, "操作A: 前の長さ × 2/3", ha="right", va="center", fontsize=9, color=ORANGE)
    elif op == "B":
        ax.text(-0.03, y - 0.32, "操作B: 前の長さ × 2", ha="right", va="center", fontsize=9, color=RED)
    r = 1 / L
    ax.text(1.08, y, f"周波数の比 {r.numerator}/{r.denominator}" if r.denominator > 1 else "周波数の比 1", va="center", fontsize=11, color=col)
    ax.text(1.42, y, f"{C4 * float(r):.1f}Hz", va="center", fontsize=11, color=col)
ax.plot([0.5, 0.5], [-0.5, n - 0.5], ls=":", color=BLUE, lw=1)
ax.text(0.5, n - 0.35, "上のドの長さ(1/2)。これより短い弦は、1オクターブより高い音", ha="center", fontsize=9, color=BLUE)
ax.text(1.08, n - 0.35, "同じ音を周波数で書くと(長さの分数を上下ひっくり返す)", fontsize=10)
ax.set_xlim(-0.55, 1.65)
ax.set_ylim(-0.7, n)
ax.axis("off")
ax.set_title("古代の人は、弦の長さを 2/3 にしたり2倍にしたりして、ミの弦の長さ 64/81 を求めた", loc="left", fontsize=14)
fig.text(0.5, 0.02, "橙＝操作A(長さを 2/3 にする ＝ 5度上)　赤＝操作B(長さを 2倍にする ＝ 1オクターブ下)　青＝求めたミ。色の部分が鳴る",
         ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex11-弦の長さでミを求める.png", dpi=120)
print("ok")
