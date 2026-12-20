"""段階1-2(#197): 弦の長さを 2/3 にする操作(5度上)を12回くり返すと、ドの弦の長さに戻らないことを描く。

ドの弦の長さを 1 とする。毎回、前の長さを 2/3 にし(操作A)、上のドの長さ 1/2 より短くなったら2倍にする(操作B)。
12回目の音(シ♯)の弦の長さは 524288/531441(約0.9865)で、ドの長さ 1 に少し足りない。
この差が、ピタゴラス・コンマ(約23.5セント)。

ex12-弦の長さでドがずれる: 13段の図と、最後のずれを拡大した図

使い方: python s1_2_monochord_comma.py <出力フォルダ>
"""
import math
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
NAMES = ["ド", "ソ", "レ", "ラ", "ミ", "シ", "ファ♯", "ド♯", "ソ♯", "レ♯", "ラ♯", "ミ♯", "シ♯"]

rows = [(Fr(1), False)]
L = Fr(1)
for k in range(12):
    L = L * Fr(2, 3)
    doubled = L < Fr(1, 2)
    if doubled:
        L *= 2
    rows.append((L, doubled))

fig = plt.figure(figsize=(14, 12))
ax = fig.add_axes([0.03, 0.2, 0.94, 0.75])
n = len(rows)
for i, (L, doubled) in enumerate(rows):
    y = n - 1 - i
    last = i == n - 1
    col = RED if last else (GRAY if i == 0 else BLUE if i == 4 else ORANGE)
    ax.plot([0, 1], [y, y], color="#e6e6e6", lw=3, solid_capstyle="butt")
    ax.plot([0, float(L)], [y, y], color=col, lw=6, solid_capstyle="butt")
    ax.plot([0, 0], [y - 0.2, y + 0.2], color="black", lw=3)
    ax.plot([float(L)] * 2, [y - 0.25, y + 0.25], color="black", lw=2)
    ax.text(-0.02, y, f"{i}. {NAMES[i]}", ha="right", va="center", fontsize=11, fontweight="bold" if last or i == 0 else None)
    if i:
        ax.text(-0.02, y - 0.33, "× 2/3 してから × 2" if doubled else "× 2/3", ha="right", va="center", fontsize=8,
                color=RED if doubled else ORANGE)
    ax.text(1.03, y, f"長さ {float(L):.4f}", va="center", fontsize=10, color=col)
    r = 1 / L
    ax.text(1.22, y, f"{C4 * float(r):.1f}Hz", va="center", fontsize=10, color=col)
ax.plot([1, 1], [-0.5, n - 0.5], ls=":", color=GRAY, lw=1)
ax.text(1.0, n - 0.3, "ドの長さ 1", ha="center", fontsize=9, color=GRAY)
ax.plot([0.5, 0.5], [-0.5, n - 0.5], ls=":", color=BLUE, lw=1)
ax.text(0.5, n - 0.3, "上のドの長さ 1/2(これより短くなったら2倍にする)", ha="center", fontsize=9, color=BLUE)
ax.set_xlim(-0.3, 1.42)
ax.set_ylim(-0.7, n)
ax.axis("off")
ax.set_title("弦の長さを 2/3 にする操作を12回くり返す(1/2 より短くなったら2倍にのばす)。4番が前の図のミ", loc="left", fontsize=13)

# 拡大: ドと12回目のシ♯
az = fig.add_axes([0.12, 0.04, 0.8, 0.12])
Lb = float(rows[-1][0])
az.plot([0.97, 1.0], [1, 1], color=GRAY, lw=8, solid_capstyle="butt")
az.plot([0.97, Lb], [0, 0], color=RED, lw=8, solid_capstyle="butt")
for x, y in [(1.0, 1), (Lb, 0)]:
    az.plot([x, x], [y - 0.35, y + 0.35], color="black", lw=2)
az.text(1.0005, 1, "0. ド  長さ 1(261.6Hz)", va="center", fontsize=10, color=GRAY)
az.text(Lb + 0.0005, 0, f"12. シ♯  長さ {Lb:.4f}({C4 / Lb:.1f}Hz)", va="center", fontsize=10, color=RED)
az.annotate("", xy=(Lb, 0.5), xytext=(1.0, 0.5), arrowprops=dict(arrowstyle="<->", color=RED))
az.text((Lb + 1) / 2, 0.55, f"長さが約{(1 - Lb) * 100:.1f}%足りない ＝ 約{1200 * math.log2(1 / Lb):.1f}セント高い(ピタゴラス・コンマ)",
        ha="center", va="bottom", fontsize=10, color=RED)
az.set_xlim(0.975, 1.012)
az.set_ylim(-0.6, 1.6)
az.axis("off")
az.set_title("拡大: 弦の右端の近くだけを、横に約30倍に広げて描いた", loc="left", fontsize=11)
fig.savefig(f"{out}/ex12-弦の長さでドがずれる.png", dpi=120)
print(rows[-1][0], Lb)
