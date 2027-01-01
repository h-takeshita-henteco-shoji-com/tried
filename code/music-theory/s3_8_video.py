"""段階3-8(#217)の動画用の図。記事の図は縦に長いか、案の記号が入っているので、作り直す。

ex33-そろうまでの長さ: 26通りのうち8通りの、頭がそろうまでの長さ。字を大きくした
ex34-モチーフの置き方: ex25 と同じ図。題から案の記号を外した
ex35-11の目盛り: ハイライト用。ex04 の上の段だけ(答えになる5つの拍を見せない)
使い方: python s3_8_video.py <出力フォルダ>(s3_8_motif.py の計算も一緒に実行される)
"""
import sys
from math import lcm

from matplotlib.patches import Rectangle

from s3_8_motif import G11, H11, POS11, one_bar
from stage3_overview import DARK, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
fig, ax = plt.subplots(figsize=(15, 7.6))
ax.text(0, 0.75, "頭がそろうまでの長さ(1分に240拍の場合)。26通りのうちの、8通り", fontsize=17, fontweight="bold")
for k, c in enumerate(((2, 4), (2, 3), (3, 4), (5, 7), (3, 4, 5), (3, 5, 7), (2, 3, 5, 7), (3, 4, 5, 7))):
    L, y = lcm(*c), -k * 0.85
    gray = 2 in c and 4 in c
    ax.add_patch(Rectangle((0, y), L / 420 * 10, 0.6, facecolor="#bbbbbb" if gray else DARK))
    ax.text(-0.15, y + 0.3, "・".join(map(str, c)), ha="right", va="center", fontsize=19, fontweight="bold", color="#888" if gray else "#111")
    s = L / 4
    ax.text(L / 420 * 10 + 0.12, y + 0.3, f"{L}拍　" + (f"{s:g}秒" if s < 60 else f"{int(s // 60)}分{s % 60:g}秒"), va="center", fontsize=18)
ax.set_xlim(-2.0, 12.6), ax.set_ylim(-7 * 0.85 - 0.2, 1.3), ax.axis("off")
fig.savefig(f"{out}/ex33-そろうまでの長さ.png", dpi=130, bbox_inches="tight")
plt.close(fig)

one_bar("8分の11拍子(コパニツァの拍)に、モチーフの8つの音を置く", POS11, 11, G11,
        [("低い太鼓", lambda i: DARK if i in H11 else None), ("高い太鼓", lambda i: "#b5453c" if i not in H11 else None)],
        (("短い", "短い", "長い", "短い", "短い"), "1マスが、1目盛り。長い拍に、ファ・ミ・レの3つの音が入る"), "ex34-モチーフの置き方")

fig, ax = plt.subplots(figsize=(14, 4.4))
for i in range(11):
    ax.add_patch(Rectangle((i + 0.03, 1.0), 0.94, 1.3, facecolor=DARK))
    ax.text(i + 0.5, 1.65, str(i + 1), ha="center", va="center", fontsize=26, color="white", fontweight="bold")
ax.text(5.5, 2.75, "1小節 = 8分音符11個", ha="center", fontsize=22, fontweight="bold")
ax.set_xlim(-0.2, 11.2), ax.set_ylim(0.6, 3.3), ax.axis("off")
fig.savefig(f"{out}/ex35-11の目盛り.png", dpi=130, bbox_inches="tight")
