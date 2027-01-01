"""段階3-8(#217): ex07(3拍の旋律と4拍のドラム)の音と同じ中身の図。12拍分。

ex31-3拍の旋律と4拍のドラム。旋律は s3_8_phrase.PHRASE をそのまま使う。色は、総当たりの図(ex18、ex20)とそろえて、3拍が青、4拍が緑
使い方: python s3_8_phrase_figure.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from s3_8_phrase import PHRASE
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
GREEN, BROWN = "#2f8f4e", "#b5453c"
NAME = {2: "レ", 3: "ミ♭", 5: "ファ"}
fig, ax = plt.subplots(figsize=(15, 6.6))
for c in range(4):
    x = c * 3
    ax.add_patch(Rectangle((x + 0.02, 5.0), 2.96, 0.5, facecolor=DARK))
    ax.text(x + 1.5, 5.25, f"旋律の{c + 1}小節目(3拍)", ha="center", va="center", color="white", fontsize=13)
    for p, s, d in PHRASE:
        ax.add_patch(Rectangle((x + p + 0.02, 3.3 + (s - 2) * 0.33), d - 0.04, 0.46, facecolor=DARK))
        ax.text(x + p + d / 2, 3.53 + (s - 2) * 0.33, NAME[s], ha="center", va="center", color="white", fontsize=12 if d >= 0.5 else 9.5)
for c in range(3):
    x = c * 4
    ax.add_patch(Rectangle((x + 0.02, 0.5), 3.96, 0.5, facecolor=GREEN))
    ax.text(x + 2, 0.75, f"ドラムの{c + 1}小節目(4拍)", ha="center", va="center", color="white", fontsize=13)
for i in range(12):
    for y, on, col in ((2.6, True, "#aaaaaa"), (1.9, i % 2 == 1, BROWN), (1.2, i % 2 == 0, GREEN)):
        ax.add_patch(Rectangle((i + 0.02, y), 0.96, 0.55, facecolor=col if on else "#f1f1f1"))
    ax.text(i + 0.5, 2.87, str(i + 1), ha="center", va="center", fontsize=12.5)
for y, t in ((5.25, ""), (3.9, "旋律"), (2.87, "メトロノーム(共通の拍)"), (2.17, "スネア"), (1.47, "バスドラム")):
    ax.text(-0.2, y, t, ha="right", va="center", fontsize=13)
for x in (0, 12):
    ax.plot([x, x], [0.4, 5.75], color=RED, lw=2.6)
    ax.text(x, 5.9, "頭がそろう(鐘)", ha="center", fontsize=12.5, color=RED)
ax.set_xlim(-3.1, 13), ax.set_ylim(0.3, 6.2), ax.axis("off")
fig.savefig(f"{out}/ex31-3拍の旋律と4拍のドラム.png", dpi=130, bbox_inches="tight")
