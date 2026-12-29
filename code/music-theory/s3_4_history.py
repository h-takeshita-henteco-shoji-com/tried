"""段階3-4(#213)の図 ex19: 刻みが、跳ねる3つ分け → 均等な2つ分け → 4つ分け と変わったこと(1拍の分け方)。
使い方: python s3_4_history.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from stage3_overview import DARK, GRAY, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE = "#e08a00"
ROWS = [("跳ねる刻み", "初めのころのロックンロール", 3, {0: DARK, 1: "#c9d8f3", 2: RED}, "1拍を3つに分け、1つ目と3つ目で鳴らす(1つ目は、2つ分のばす)"),
        ("均等な刻み", "1960年代のロック", 2, {0: DARK, 1: RED}, "1拍を、同じ長さの2つに分ける"),
        ("16分音符の刻み", "ニューオーリンズの R&B、ファンク", 4, {0: DARK, 1: ORANGE, 2: RED, 3: ORANGE}, "2つを、それぞれ半分に分ける")]
fig, ax = plt.subplots(figsize=(13, 7))
W = 9
for r, (name, when, n, hits, note) in enumerate(ROWS):
    y = 4.9 - r * 2.2
    ax.text(-0.25, y + 0.62, name, ha="right", va="center", fontsize=14, fontweight="bold")
    ax.text(-0.25, y + 0.2, when, ha="right", va="center", fontsize=10.5, color="#555")
    ax.text(0.1, y + 1.02, note, fontsize=12.5)
    for i in range(n):
        c = hits.get(i)
        ax.add_patch(Rectangle((W / n * i + 0.04, y), W / n - 0.08, 0.8, facecolor=c or "white", edgecolor=c or GRAY, lw=1.2))
        ax.text(W / n * (i + 0.5), y + 0.4, "のばす" if c == "#c9d8f3" else "鳴らす", ha="center", va="center", fontsize=12, color="#333" if c == "#c9d8f3" else "white")
    if r < 2:
        ax.annotate("", xy=(W + 0.6, y - 1.5), xytext=(W + 0.6, y + 0.3), arrowprops=dict(arrowstyle="->", lw=2.5, color="#555"))
for x in (0, W):
    ax.plot([x, x], [0.35, 5.85], color="#000", lw=1.6, zorder=0)
ax.text(0, 0.02, "1拍の頭", fontsize=11)
ax.text(W, 0.02, "次の拍の頭", fontsize=11, ha="center")
ax.text(W + 0.8, 4.3, "同じ長さの\n2つになる", fontsize=12, va="center", linespacing=1.5)
ax.text(W + 0.8, 2.1, "それぞれを\n半分にする", fontsize=12, va="center", linespacing=1.5)
ax.set_xlim(-4.0, 11.6)
ax.set_ylim(-0.2, 6.4)
ax.axis("off")
fig.savefig(f"{out}/ex19-刻みの移り変わり.png", dpi=150, bbox_inches="tight")
