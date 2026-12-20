"""段階1-3〜1-5(#201〜#203)のまとめ: 4つの音律を、1本の数直線に縦に並べて比べる図。

平均律(12に等しく分ける)、三分損益法の十二律(3:2 を積み重ねる。ピタゴラス音律と同じ作り方)、
22シュルティ(となりの比 256/243、25/24、81/80 の割り当てから計算。s1_4_shruti.py と同じ)、
スレンドロの型(1オクターブを5つに等しく分ける。実際はガムランごとに違う)。

ex08-4つの音律を比べる図: 起点からの高さ(セント)を縦に並べる

使い方: python s1_3_compare.py <出力フォルダ>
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
c = lambda r: 1200 * math.log2(r)

eq = list(range(0, 1300, 100))
# 三分損益法: 黄鐘から 2/3 と 4/3 を交互に(長さ)。周波数は逆数。1オクターブに収める
lu, r = [], Fr(1)
for i in range(12):
    lu.append(c(r))
    r = r * Fr(3, 2) if i % 2 == 0 else r * Fr(3, 4)
    while r >= 2:
        r /= 2
    while r < 1:
        r *= 2
lu = sorted(lu) + [1200]
P, N, M = Fr(256, 243), Fr(25, 24), Fr(81, 80)
STEP = {**{a: P for a in [0, 4, 8, 12, 13, 17, 21]}, **{a: N for a in [2, 6, 10, 15, 19]},
        **{a: M for a in [1, 3, 5, 7, 9, 11, 14, 16, 18, 20]}}
sh = [Fr(1)]
for i in range(22):
    sh.append(sh[-1] * STEP[i])
sh = [c(x) for x in sh]
sl = [0, 240, 480, 720, 960, 1200]

rows = [("西洋の平均律\n12に等しく分ける", eq, "#1f5fbf"),
        ("中国の十二律\n3:2 を積み重ねる", lu, "#c0392b"),
        ("インドの22シュルティ\n大きさの違う22の音程", sh, "#2a8a3a"),
        ("ジャワのスレンドロの型\n5つに等しく分ける", sl, "#e07b00")]
fig, ax = plt.subplots(figsize=(14, 6))
for i, (name, cs, col) in enumerate(rows):
    y = 3 - i
    for x in cs:
        ax.plot([x, x], [y - 0.28, y + 0.28], color=col, lw=2)
    ax.text(-30, y, name, ha="right", va="center", fontsize=11, color=col)
    ax.text(1230, y, f"{len(cs) - 1}音", ha="left", va="center", fontsize=11, color=col)
for x in eq:
    ax.axvline(x, color="#dddddd", lw=0.8, zorder=0)
ax.text(lu[5], 2.36, "仲呂(ファ)\n平均律より約22セント高い", ha="center", fontsize=9, color="#c0392b")
ax.text(sl[1], -0.62, "240セント:\n平均律の音と一致しない", ha="center", fontsize=9, color="#e07b00")
ax.set_xlim(-380, 1320)
ax.set_ylim(-0.9, 3.75)
ax.set_yticks([])
ax.set_xticks(eq)
ax.set_xlabel("起点の音(ド・黄鐘・サ)からの高さ(セント。100セント＝平均律の半音1つ)")
ax.set_title("同じ1オクターブを、4つの地域はどう分けたか(縦の細い線は平均律の12音の位置)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex08-4つの音律を比べる図.png", dpi=120)
print([round(x, 1) for x in lu])
