"""段階3-7(#216): 2、3、4、5、7 から2つ以上を選ぶ、総当たりの26通り。同じ長さ(2.4秒)を、それぞれの数に分けて重ねる。

ex20-総当たり-1-2つの組: 10通り
ex20-総当たり-2-3つ以上の組: 16通り
ex32、ex33: 動画用に、段を選んで大きくした図
ex21-総当たりの音/NN-a対b….mp3: 各4回くり返す(wav は残さない)
音色: 2 = 低い太鼓(足の音)、3 = 中くらいの太鼓、4 = 高い太鼓、5 = 鉄のベル、7 = 木の棒
使い方: python s3_7_all.py <出力フォルダ>
"""
import os
import sys
from fractions import Fraction
from itertools import combinations
from math import lcm

from matplotlib.patches import Rectangle

from drums import Track
from ewe import BELL, CLAVE, FOOT, HIGH3, LOW2
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
NUM = (2, 3, 4, 5, 7)
COL = {2: "#555555", 3: DARK, 4: "#2f8f4e", 5: "#e08a00", 7: "#7a4fb0"}
SND = {2: (FOOT, 0.9), 3: (LOW2, 0.7), 4: (HIGH3, 0.5), 5: (BELL, 0.3), 7: (CLAVE, 0.3)}
ALL = [c for k in range(2, 6) for c in combinations(NUM, k)]


def hits(c):
    d = {}
    for n in c:
        for i in range(n):
            d.setdefault(Fraction(i, n), []).append(n)
    return dict(sorted(d.items()))


name = lambda c: "対".join(map(str, c))
pats = {}
for c in ALL:
    h = hits(c)
    pats.setdefault(tuple(h), []).append(c)
    both = [str(k) for k, v in h.items() if len(v) > 1 and k > 0]
    print(f"{name(c):<12} 刻み{lcm(*c):>4} 音の位置{len(h):>3} 頭のほかに重なる所 {len(both)} 左右対称 {all((1 - k) % 1 in h for k in h)}")
print("全部", len(ALL), "通り / 2と4を両方含む", sum(2 in c and 4 in c for c in ALL), "通り / 打つ位置の違う形", len(pats))

W = 10.0


def draw(sets, fname, title, rowh):
    fig, ax = plt.subplots(figsize=(14.5, sum(rowh(c) for c in sets) * 0.62 + 1.6))
    y = 0
    ax.text(0, 1.15, title, fontsize=14, fontweight="bold")
    for t, x in (("共通の\n目盛り", 10.95), ("音が鳴る\n位置の数", 12.35)):
        ax.text(x, 0.55, t, ha="center", va="center", fontsize=11.5, linespacing=1.3)
    for c in sets:
        h = hits(c)
        gray = 2 in c and 4 in c
        y0 = y
        for n in c:
            y -= 0.42
            ax.plot([0, W], [y + 0.18] * 2, color="#dddddd", lw=1, zorder=0)
            for i in range(n):
                ax.add_patch(Rectangle((W * i / n, y), 0.12, 0.36, facecolor=COL[n]))
            ax.text(-0.12, y + 0.18, str(n), ha="right", va="center", fontsize=10.5, color=COL[n])
        mid = (y0 + y) / 2
        ax.text(-0.55, mid, name(c), ha="right", va="center", fontsize=13.5, fontweight="bold", color="#999" if gray else "#111")
        ax.text(10.95, mid, str(lcm(*c)), ha="center", va="center", fontsize=13)
        ax.text(12.35, mid, str(len(h)), ha="center", va="center", fontsize=13)
        y -= rowh(c) - 0.42 * len(c)
        ax.plot([-2.6, 13], [y + 0.14] * 2, color="#bbbbbb", lw=0.7)
    ax.plot([0, 0], [y + 0.14, 0.05], color=RED, lw=2), ax.plot([W, W], [y + 0.14, 0.05], color=RED, lw=2)
    ax.text(0, 0.3, "頭", ha="center", fontsize=11.5, color=RED), ax.text(W, 0.3, "次の頭", ha="center", fontsize=11.5, color=RED)
    if any(2 in c and 4 in c for c in sets):
        ax.text(0, y - 0.35, "うすい灰色の組は、2と4を両方含む。2の音は、すべて4の音と重なるので、2を抜いた組と、打つ位置が同じになる", fontsize=11.5)
    ax.set_xlim(-2.8, 13.2), ax.set_ylim(y - 0.6, 1.5), ax.axis("off")
    fig.savefig(f"{out}/{fname}.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


rh = lambda c: 0.42 * len(c) + 0.3
draw([c for c in ALL if len(c) == 2], "ex20-総当たり-1-2つの組", "2つを重ねる組　10通り", rh)
draw([c for c in ALL if len(c) > 2], "ex20-総当たり-2-3つ以上の組", "3つ以上を重ねる組　16通り", rh)
draw([c for c in ALL if len(c) > 2][-4:], "ex32-3つ以上の組の下の4段", "3つ以上を重ねる組　16通りのうち、下の4段", rh)  # 動画用
draw([(2, 3), (5, 7), (3, 4, 5, 7)], "ex33-聴き比べる3つの組", "聴き比べる3つの組", rh)  # 動画用

d = f"{out}/ex21-総当たりの音"
os.makedirs(d, exist_ok=True)
for k, c in enumerate(ALL):
    t = Track(25)
    for n in c:
        x, g = SND[n]
        for i in range(4 * n + 1):
            t.add(x, i / n, g * (1.25 if i % n == 0 else 1))
    f = f"{d}/{k + 1:02d}-{name(c)}.wav"
    t.save(f)
    os.remove(f)
