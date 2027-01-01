"""段階3-7(#216): 3対2と3対4のほかの比。同じ長さ(2.4秒)を、2つの違う数に分けて重ねる。

ex18-いろいろな比: 6つの比を、同じ幅で並べた図
ex19-N-a対b: a に分ける側だけ2回 → b に分ける側だけ2回 → 同時に4回。頭でベルを鳴らす(a は高いベル、b は低いベル)
使い方: python s3_7_ratios.py <出力フォルダ>
"""
import sys
from math import gcd, lcm

from matplotlib.patches import Rectangle

from drums import Track
from ewe import BELL, BELL_LOW, HIGH3, LOW2
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE = "#e08a00"
RATIOS = ((3, 2), (4, 3), (5, 2), (5, 3), (5, 4), (7, 4))

fig, ax = plt.subplots(figsize=(14.5, 10.4))
W = 10.0
for k, (a, b) in enumerate(RATIOS):
    y = 9.3 - k * 1.62
    assert gcd(a, b) == 1
    ax.text(-0.35, y + 0.55, f"{a}対{b}", ha="right", va="center", fontsize=17, fontweight="bold")
    for n, c, dy in ((a, ORANGE, 0.6), (b, DARK, 0.0)):
        for i in range(n):
            x = W * i / n
            ax.add_patch(Rectangle((x, y + dy), W / n - 0.05, 0.5, facecolor=c, alpha=0.25))
            ax.add_patch(Rectangle((x, y + dy), 0.13, 0.5, facecolor=c))
            ax.text(x + 0.3, y + dy + 0.25, str(i + 1), va="center", fontsize=12, color="#222")
    for x in (0, W):
        ax.plot([x, x], [y - 0.1, y + 1.2], color=RED, lw=2.5)
    ax.text(W + 0.3, y + 0.55, f"共通の目盛り　{lcm(a, b)}", va="center", fontsize=13)
ax.text(0, 10.85, "頭がそろう", ha="center", fontsize=12, color=RED)
ax.text(W, 10.85, "頭がそろう", ha="center", fontsize=12, color=RED)
ax.text(0, 0.62, "どの比も、2つの音が同時に鳴るのは、頭の1か所だけ", fontsize=13.5)
ax.set_xlim(-1.8, 13.6), ax.set_ylim(0.4, 11.2), ax.axis("off")
fig.savefig(f"{out}/ex18-いろいろな比.png", dpi=140, bbox_inches="tight")

for k, (a, b) in enumerate(RATIOS):
    t = Track(25)  # 1拍 = 同じ長さの1回分 = 2.4秒

    def part(at, n, cycles, x, bell):
        for c in range(cycles):
            t.add(bell, at + c, 0.38)
            for i in range(n):
                t.add(x, at + c + i / n, 0.75 if i == 0 else 0.5)

    part(0, a, 2, HIGH3, BELL), part(2.25, b, 2, LOW2, BELL_LOW)
    part(4.5, a, 4, HIGH3, BELL), part(4.5, b, 4, LOW2, BELL_LOW)
    for x, g in ((HIGH3, 0.75), (LOW2, 0.75), (BELL, 0.38), (BELL_LOW, 0.38)):
        t.add(x, 8.5, g)
    t.save(f"{out}/ex19-{k + 1}-{a}対{b}の音.wav")
print("aだけ 0秒 / bだけ", 2.25 * 2.4, "秒 / 同時", 4.5 * 2.4, "秒")
