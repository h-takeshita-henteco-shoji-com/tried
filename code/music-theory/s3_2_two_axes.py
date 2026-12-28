"""段階3-2(#211)の座学の補い: 8ビート(刻みの細かさ)とバックビート(強調の位置)は、別々に付け外しできる。

ex13-8ビートとバックビートの違い(図)、ex14-8ビートとバックビートの違いの音(1 → 2 → 3 → 4 を4小節ずつ)
使い方: python s3_2_two_axes.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, DARK, RED, GRAY = "#9ecbff", "#4a7fd6", "#d00000", "#cccccc"
Q, E = [0, 2, 4, 6], list(range(8))
# 名前, ハイハット, スネア, 図の位置
P = [("1　どちらもない", Q, [0, 4], 0, 1), ("2　8ビートだけ", E, [0, 4], 1, 1),
     ("3　バックビートだけ", Q, [2, 6], 0, 0), ("4　両方ある(ロックの基本の形)", E, [2, 6], 1, 0)]

fig, ax = plt.subplots(figsize=(15, 7.4))
for name, hat, sn, gx, gy in P:
    x0, y0 = gx * 10.6, gy * 3.7
    ax.text(x0, y0 + 2.45, name, fontsize=13, fontweight="bold")
    for p in range(0, 8, 2):
        ax.text(x0 + p + 0.5, y0 + 2.05, str(p // 2 + 1), ha="center", fontsize=10, color="#555")
    for k, (lab, hits, c) in enumerate([("ハイハット", hat, BLUE), ("バスドラム", [0, 4], DARK), ("スネア", sn, RED)]):
        y = y0 + 1.35 - k * 0.6
        ax.text(x0 - 0.15, y + 0.27, lab, ha="right", va="center", fontsize=10)
        for p in range(8):
            ax.add_patch(Rectangle((x0 + p, y), 1, 0.55, facecolor=c if p in hits else "white", edgecolor=GRAY))
    for b in (0, 8):
        ax.plot([x0 + b] * 2, [y0 + 0.1, y0 + 1.95], color="#000", lw=2)
ax.text(4, 7.0, "刻みは4分音符(1小節に4回)", ha="center", fontsize=13, color=DARK)
ax.text(14.6, 7.0, "刻みは8分音符(1小節に8回)= 8ビート", ha="center", fontsize=13, color=DARK)
ax.text(-2.3, 4.7, "スネアは\n1と3", ha="center", va="center", fontsize=13, color=RED)
ax.text(-2.3, 1.0, "スネアは\n2と4\n= バック\nビート", ha="center", va="center", fontsize=13, color=RED)
ax.set_xlim(-3.2, 18.8)
ax.set_ylim(-0.1, 7.5)
ax.axis("off")
fig.savefig(f"{out}/ex13-8ビートとバックビートの違い.png", dpi=140, bbox_inches="tight")

t, at = Track(120), 0
for name, hat, sn, _, _ in P:
    print(round(at * t.beat, 1), "秒", name)
    for bar in range(4):
        for p in hat:
            t.add(HAT, at + p / 2, 0.3)
        for p in (0, 4):
            t.add(KICK, at + p / 2, 0.8)
        for p in sn:
            t.add(SNARE, at + p / 2, 0.55)
        at += 4
    at += 2
t.save(f"{out}/ex14-8ビートとバックビートの違いの音.wav")
