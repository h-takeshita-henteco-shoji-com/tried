"""段階3-8(#217): ポリメーターを、段ごとに違う拍子記号で書いた楽譜。上が4分の3拍子で4小節、下が4分の4拍子で3小節。

楽譜作成ソフトは、段ごとに小節の長さを変える書き方が苦手なので、matplotlib で五線から描く(音部記号は省いた)。音は ex01、ex02 と同じ。
ex06-拍子を分けて書いた楽譜
使い方: python s3_8_polymeter_staff.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Ellipse

from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
S, X0 = 0.28, 2.3  # 線の間隔、1拍目の位置
INK = "#111111"
fig, ax = plt.subplots(figsize=(15, 7.8))


def staff(y):
    for k in range(5):
        ax.plot([0, X0 + 12], [y + k * S] * 2, color="#555", lw=1, zorder=1)


def bars(y, beats, n, c):
    for b in range(1, 12 // beats + 1):
        x = X0 + b * beats - 0.22
        ax.plot([x, x], [y, y + 4 * S], color=INK, lw=2, zorder=2)
    for b in range(12 // beats):
        a = X0 + b * beats - 0.1
        ax.plot([a, a + beats - 0.25], [y + n] * 2, color=c, lw=3, solid_capstyle="butt")
        ax.text(a + (beats - 0.25) / 2, y + n + 0.2, f"{b + 1}小節目", ha="center", fontsize=12.5, color=c)


def meter(y, a, b):
    for t, d in ((a, 3), (b, 1)):
        ax.text(1.5, y + d * S, t, ha="center", va="center", fontsize=25, fontweight="bold", color=INK)


def pair(x, pos, c, y, cross=False):
    """8分音符2つ(連桁)。pos は下の線を0とし、線の間隔の半分を1とする"""
    top = y + 4 * S + 0.55
    for j, (ps, cc) in enumerate(zip(pos, c)):
        px = x + j * 0.5
        low = min(ps)
        for p in ps:
            py = y + p * S / 2
            if cross and p == max(ps):
                for s in (1, -1):
                    ax.plot([px - 0.09, px + 0.09], [py - 0.09 * s, py + 0.09 * s], color=cc, lw=2, zorder=4)
            else:
                ax.add_patch(Ellipse((px, py), 0.27, 0.2, angle=20, color=cc, zorder=4))
        ax.plot([px + 0.12] * 2, [y + low * S / 2 + 0.03, top], color=cc, lw=1.5, zorder=3)
    ax.plot([x + 0.11, x + 0.63], [top] * 2, color=INK, lw=5, solid_capstyle="butt", zorder=3)


yu, yd = 4.5, 0.6
staff(yu), staff(yd)
meter(yu, "3", "4"), meter(yd, "4", "4")
bars(yu, 3, 2.2, RED), bars(yd, 4, 2.2, DARK)
for i in range(12):
    p = (3, 5, 7)[i % 3]  # へ音記号の、ド(C3)、ミ、ソ
    h = i % 3 == 0
    pair(X0 + i, [[p], [p]], [RED if h else INK, INK], yu)
    ax.text(X0 + i, yu - 0.45, str(i % 3 + 1), ha="center", fontsize=16, color=RED if h else "#333", fontweight="bold" if h else None)
    h = i % 4 == 0
    drum = 1 if i % 2 == 0 else 5
    pair(X0 + i, [[drum, 9], [9]], [DARK if h else INK, INK], yd, cross=True)
    ax.text(X0 + i, yd - 0.45, str(i % 4 + 1), ha="center", fontsize=16, color=DARK if h else "#333", fontweight="bold" if h else None)
for x, t in ((X0, "頭がそろう"), (X0 + 12, "次にそろう")):
    ax.plot([x, x], [yd - 0.65, yu + 2.95], color="#888", lw=1.5, ls="--", zorder=0)
    ax.text(x, yu + 3.05, t, ha="center", fontsize=12.5, color="#444")
ax.text(-0.15, yu + 2 * S, "ギターの役\n4分の3拍子", ha="right", va="center", fontsize=13.5, linespacing=1.5)
ax.text(-0.15, yd + 2 * S, "ドラムの役\n4分の4拍子", ha="right", va="center", fontsize=13.5, linespacing=1.5)
ax.set_xlim(-2.1, X0 + 12.7), ax.set_ylim(-0.3, 7.9), ax.axis("off")
fig.savefig(f"{out}/ex06-拍子を分けて書いた楽譜.png", dpi=130, bbox_inches="tight")
