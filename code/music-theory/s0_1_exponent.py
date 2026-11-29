"""段階0-1(#190): 12平均律を指数で表す図。

12平均律では、ドから半音 n 個上の音は、ドの 2^(n/12) 倍。
指数(n/12)で横に並べると、12の鍵は等間隔になる。
純正な比(5度=3/2 など)の位置を重ねると、平均律の鍵からわずかにずれている。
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
plt.rcParams["mathtext.fontset"] = "cm"

out = sys.argv[1] if len(sys.argv) > 1 else "out"
NAMES = ["ド", "ド♯", "レ", "レ♯", "ミ", "ファ", "ファ♯", "ソ", "ソ♯", "ラ", "ラ♯", "シ", "ド"]
WHITE = {0, 2, 4, 5, 7, 9, 11, 12}
PURE = {4: ("5/4", 5 / 4), 5: ("4/3", 4 / 3), 7: ("3/2", 3 / 2), 12: ("2", 2.0)}
ORANGE, BLUE = "#e07b00", "#1f5fbf"

fig, ax = plt.subplots(figsize=(12, 4.4))
for n in range(13):
    x = n / 12
    v = 2 ** x
    ax.plot([x, x], [0, 1], color=ORANGE, lw=2 if n in WHITE else 1)
    ax.text(x, 1.08, NAMES[n], ha="center", fontsize=11 if n in WHITE else 9)
    ax.text(x, -0.13, rf"$2^{{\frac{{{n}}}{{12}}}}$", ha="center", fontsize=13, color=ORANGE)
    ax.text(x, -0.28, f"{v:.4f}", ha="center", fontsize=8.5, color="#555555")
for n, (label, r) in PURE.items():
    x = math.log2(r)
    ax.plot(x, 0.5, "v", color=BLUE, ms=10)
    ax.text(x, 0.62, f"純正 {label}\n={r:.4f}", ha="center", fontsize=8.5, color=BLUE)
ax.set_xlim(-0.04, 1.04)
ax.set_ylim(-0.35, 1.25)
ax.axis("off")
ax.set_title(r"12平均律:ドから半音 $n$ 個上は $2^{\frac{n}{12}}$ 倍。指数で並べると12の鍵盤は等間隔(青▼は純正な比の位置)", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex27-12平均律を指数で表す.png", dpi=200)
print("ok")
