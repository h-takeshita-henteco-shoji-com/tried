"""段階3-7(#216): ポリリズムとポリメーターの違い。どちらも「3」と「4」を重ねて比べる。

ex15-ポリリズムとポリメーター: 何がそろい、何がずれるかを、上下に並べた図
ex16-ポリメーターの音: 3拍子だけ → 4拍子だけ → 同時(24拍)。1拍0.4秒
ex17-ポリリズムの音: 3つに分けるだけ → 4つに分けるだけ → 同時(6小節)。1小節1.6秒
小節の頭でベルを鳴らす(3の側は高いベル、4の側は低いベル)。音は合成(ewe.py)
使い方: python s3_7_polymeter.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import Track
from ewe import BELL, BELL_LOW, HIGH3, LOW2
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, LO, LB = "#e08a00", "#f5d9ae", "#c3d4f3"


def row(ax, y, w, per, n, c, pale, label):
    """幅 w の升目を n 個。per 個ごとに小節の頭(濃い色)"""
    for i in range(n):
        head = i % per == 0
        ax.add_patch(Rectangle((i * w, y), w, 0.72, facecolor=c if head else pale, edgecolor="white", lw=2.5))
        ax.text(i * w + w / 2, y + 0.36, str(i % per + 1), ha="center", va="center", fontsize=14 if head else 12.5, color="white" if head else "#333", fontweight="bold" if head else None)
    ax.text(-0.2, y + 0.36, label, ha="right", va="center", fontsize=12.5, linespacing=1.35)


fig, ax = plt.subplots(figsize=(14, 8.6))
for y0, title, a, b, heads, t1, t2 in (
    (5.0, "ポリメーター　1拍の長さは同じ。小節の長さが違う", (1, 3, 12, "3拍子\n(3拍で1小節)"), (1, 4, 12, "4拍子\n(4拍で1小節)"), (0, 12), "1拍ずつの打つ所は、いつもそろう。小節の頭は、ずれていく", "頭が次にそろうのは、12拍あと"),
    (0.4, "ポリリズム　小節の長さは同じ。中の分け方が違う", (4 / 3, 3, 9, "1小節を\n3つに分ける"), (1, 4, 12, "1小節を\n4つに分ける"), (0, 4, 8, 12), "小節の頭は、いつもそろう。小節の途中の打つ所は、ずれる", "頭は、毎回の小節でそろう")):
    ax.text(0, y0 + 3.5, title, fontsize=15, fontweight="bold")
    row(ax, y0 + 2.05, *a[:3], ORANGE, LO, a[3])
    row(ax, y0 + 1.15, *b[:3], DARK, LB, b[3])
    for h in heads:
        ax.plot([h, h], [y0 + 1.0, y0 + 2.88], color=RED, lw=3)
        ax.text(h, y0 + 3.1, "頭がそろう", ha="center", va="center", fontsize=11.5, color=RED)
    ax.text(0, y0 + 0.65, t1, fontsize=13, va="center")
    ax.text(12, y0 + 0.65, t2, fontsize=12.5, va="center", ha="right", color=RED)
ax.set_xlim(-2.0, 12.6), ax.set_ylim(0.7, 8.9), ax.axis("off")
fig.savefig(f"{out}/ex15-ポリリズムとポリメーター.png", dpi=150, bbox_inches="tight")


def part(t, at, w, per, n, x, bell):
    for i in range(n):
        t.add(x, at + i * w, 0.75 if i % per == 0 else 0.42)
        if i % per == 0:
            t.add(bell, at + i * w, 0.38)


for name, w3, n3, gap in (("ex16-ポリメーターの音", 1, 12, 12), ("ex17-ポリリズムの音", 4 / 3, 9, 12)):
    t = Track(150)
    part(t, 0, w3, 3, n3, HIGH3, BELL)
    part(t, 14, 1, 4, 12, LOW2, BELL_LOW)
    part(t, 28, w3, 3, n3 * 2, HIGH3, BELL)
    part(t, 28, 1, 4, 24, LOW2, BELL_LOW)
    for x, b in ((HIGH3, BELL), (LOW2, BELL_LOW)):  # 最後に頭をそろえて終わる
        t.add(x, 52, 0.75), t.add(b, 52, 0.38)
    print(name, "3だけ 0秒 / 4だけ", round(14 * t.beat, 1), "秒 / 同時", round(28 * t.beat, 1), "秒 / 途中でそろう", round(40 * t.beat, 1), "秒 / 終わり", round(52 * t.beat, 1), "秒")
    t.save(f"{out}/{name}.wav")
