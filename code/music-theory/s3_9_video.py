"""段階3-9(#218)の動画用の図。

ex25-くり返しと間と最後の音: 完成の曲の、39.9秒から終わりまで(動画のハイライト)
ex27-5つの息: ex01 の「拍のない形」だけを大きくした図
ex28-12段と序破急: 「鶴の巣籠」の段を、序、破、急に分けた図
使い方: python s3_9_video.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from s3_9_motif import GREEN, ROLL
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"


def done(fig, ax, xl, yl, name):
    ax.set_xlim(*xl), ax.set_ylim(*yl), ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


# ---- ex25 ----
fig, ax = plt.subplots(figsize=(14.5, 6.2))
x = 0.0
for i, d in enumerate(ROLL):
    ax.add_patch(Rectangle((x + 0.02, 2.3 if i % 2 == 0 else 1.9), d - 0.04, 0.9, facecolor=DARK))
    x += d
ax.text(x / 2, 3.5, "くり返しが、だんだん速くなる", ha="center", fontsize=16, color=DARK)
ax.add_patch(Rectangle((x, 1.2), 3.5, 2.7, facecolor=RED, alpha=0.13))
ax.text(x + 1.75, 2.55, "音がない\n3.5秒", ha="center", va="center", fontsize=22, color=RED, fontweight="bold", linespacing=1.5)
ax.add_patch(Rectangle((x + 3.5, 2.6), 7, 0.9, facecolor=GREEN))
ax.text(x + 7, 3.05, "最後の音", ha="center", va="center", fontsize=17, color="white")
ax.annotate("次の音は、いつ来るか", xy=(x + 3.5, 1.2), xytext=(x + 3.5, 0.35), ha="center", va="center", fontsize=18, fontweight="bold", arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#222"))
done(fig, ax, (-0.2, x + 10.7), (0, 4.9), "ex25-くり返しと間と最後の音")

# ---- ex27 ----  ex01 と同じ長さ
BR = [(4.6, 1.3), (5.2, 2.1), (6.3, 0.8), (4.1, 2.6), (7.0, 0)]
fig, ax = plt.subplots(figsize=(15, 5.6))
x = 0.0
ax.text(0, 4.6, "1つのフレーズを、一息で吹く。一息の長さは、そろっていない", fontsize=18, fontweight="bold")
for k, (b, g) in enumerate(BR):
    ax.add_patch(Rectangle((x, 1.7), b, 1.5, facecolor=GREEN))
    ax.text(x + b / 2, 2.45, f"一息\n{b:.1f}秒", ha="center", va="center", fontsize=17, color="white", linespacing=1.4)
    x += b
    if g:
        ax.annotate("", xy=(x + g / 2, 1.65), xytext=(x + g / 2, 0.95), arrowprops=dict(arrowstyle="-|>", lw=2.2, color=RED))
        ax.text(x + g / 2, 0.65, "切れ目", ha="center", va="center", fontsize=14.5, color=RED, fontweight="bold")
        x += g
done(fig, ax, (-0.3, x + 0.3), (0.2, 5.2), "ex27-5つの息")

# ---- ex28 ----
fig, ax = plt.subplots(figsize=(15, 6.4))
ax.text(0, 5.6, "「鶴の巣籠」の12段と、序破急", fontsize=19, fontweight="bold")
for a, b, h, t, c in ((0, 4, "序", "鶴の飛来、巣作り", GREEN), (4, 10, "破", "ひなの誕生と子育て", DARK), (10, 12, "急", "巣立ち、親の死", RED)):
    for d in range(a, b):
        ax.add_patch(Rectangle((d + 0.04, 3.0), 0.92, 1.1, facecolor=c))
        ax.text(d + 0.5, 3.55, str(d + 1), ha="center", va="center", fontsize=20, color="white", fontweight="bold")
    ax.text((a + b) / 2, 4.55, h, ha="center", va="center", fontsize=24, color=c, fontweight="bold")
    ax.text((a + b) / 2, 2.55, t, ha="center", va="center", fontsize=15)
ax.annotate("", xy=(12, 1.5), xytext=(0, 1.5), arrowprops=dict(arrowstyle="-|>", lw=3, color="#555"))
ax.text(6, 0.95, "次第に速くなる(曲の解説による)", ha="center", va="center", fontsize=16)
done(fig, ax, (-0.2, 12.3), (0.5, 6.1), "ex28-12段と序破急")
