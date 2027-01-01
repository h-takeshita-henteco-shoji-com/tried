"""段階3-7(#216): 同じ組でも、どちらを低い音にするかで、2通りある。2つの組10通り × 2 = 20通り。

ex22-高さの入れ替え: 2対3で、低い音を入れ替えた2つの形。下に、声部の数ごとの通り数
ex23-高さの入れ替えの音/NN-a対b-aが低い.mp3: 各4回。音色は同じ太鼓で、高さだけを入れ替える(wav は残さない)
使い方: python s3_7_highlow.py <出力フォルダ>
"""
import os
import sys
from itertools import combinations
from math import comb, factorial

from matplotlib.patches import Rectangle

from drums import Track
from ewe import _drum
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE = "#e08a00"
COL = {2: DARK, 3: ORANGE}
LOW, HIGH = _drum(95, 12, 0.12), _drum(480, 22, 0.25)
W = 10.0

fig, axs = plt.subplots(2, 1, figsize=(13.5, 8.2))
for ax, lo, hi, t1, t2 in ((axs[0], 2, 3, "2を低い音にする", "低い2つを拍として数えやすい。その上に、3つの高い音が重なる"), (axs[1], 3, 2, "3を低い音にする", "低い3つを拍として数えやすい。その上に、2つの高い音が重なる")):
    ax.text(0, 3.35, t1, fontsize=14.5, fontweight="bold")
    for n, y, h, lab in ((hi, 1.95, 0.45, "高い音"), (lo, 0.85, 0.85, "低い音")):
        ax.plot([0, W], [y, y], color="#cccccc", lw=1)
        for i in range(n):
            ax.add_patch(Rectangle((W * i / n, y), 0.34, h, facecolor=COL[n]))
            ax.text(W * i / n + 0.45, y + h / 2, str(i + 1), va="center", fontsize=13)
        ax.text(-0.25, y + h / 2, f"{lab}　{n}つ", ha="right", va="center", fontsize=13, color=COL[n], fontweight="bold")
    for x in (0, W):
        ax.plot([x, x], [0.7, 2.8], color=RED, lw=2.5)
        ax.text(x, 2.95, "頭", ha="center", fontsize=12, color=RED)
    ax.text(0, 0.3, t2, fontsize=13, va="center")
    ax.set_xlim(-2.4, 10.8), ax.set_ylim(0.0, 3.8), ax.axis("off")
fig.savefig(f"{out}/ex22-高さの入れ替え.png", dpi=130, bbox_inches="tight")

d = f"{out}/ex23-高さの入れ替えの音"
os.makedirs(d, exist_ok=True)
k = 0
for a, b in combinations((2, 3, 4, 5, 7), 2):
    for lo, hi in ((a, b), (b, a)):
        k += 1
        t = Track(25)
        for n, x, g in ((lo, LOW, 0.9), (hi, HIGH, 0.45)):
            for i in range(4 * n + 1):
                t.add(x, i / n, g * (1.2 if i % n == 0 else 1))
        f = f"{d}/{k:02d}-{a}対{b}-{lo}が低い.wav"
        t.save(f)
        os.remove(f)
tot = [(n, comb(5, n), factorial(n), comb(5, n) * factorial(n), comb(5, n) * n) for n in range(2, 6)]
print("声部の数, 組の数, 高さの並べ方, 積, 最も低い音だけを区別", tot, sum(x[3] for x in tot), sum(x[4] for x in tot))
