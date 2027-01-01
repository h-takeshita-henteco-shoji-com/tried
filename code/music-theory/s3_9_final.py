"""段階3-9(#218)の完成: 案B(序破急で作る)。

ex22-拍子のない楽譜: 五線に、拍子と小節線を書かない。音の長さは、音符の右の線の長さで示す。間は、秒で書く
ex23-完成の形(ex18 の題だけを変えた図)、ex24-完成の音(ex19 と同じ音)
使い方: python s3_9_final.py <出力フォルダ>
"""
import shutil
import sys

from matplotlib.font_manager import FontProperties
from matplotlib.patches import Ellipse, Polygon

from s3_9_motif import B, GREEN, NAME, plan_b
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
STEP = {0: -2, 2: -1, 4: 0, 5: 1, 7: 2}  # 五線のいちばん下の線(ミ)から、何段上か
H = 0.17  # 1段の高さ
CLEF = FontProperties(fname="/System/Library/Fonts/Apple Symbols.ttf")

fig, ax = plt.subplots(figsize=(17, 11.4))
ax.text(-1.6, 13.9, "完成した曲の楽譜　拍子も小節線も書かない", fontsize=17, fontweight="bold")
K = {"序": 0.80, "破": 0.80, "急": 0.80}  # 1秒の幅。線の長さを、段をまたいで比べられるように、そろえる


def head(x, y, s, c, name=True, r=1.0):
    yy = y + STEP[s] * H
    if s == 0:
        ax.plot([x - 0.3, x + 0.3], [yy, yy], color="#333", lw=1.3)
    ax.add_patch(Ellipse((x, yy), 0.34 * r, 0.26 * r, angle=18, facecolor=c, edgecolor="none", zorder=5))
    if name:
        ax.text(x, y - 0.95, NAME[s], ha="center", va="center", fontsize=12.5, color=c)
    return yy


for (lab, parts), y in zip(B, (10.4, 6.3, 2.2)):
    k, x = K[lab], 1.1
    ax.text(-1.15, y + 4 * H, lab, ha="center", va="center", fontsize=25, fontweight="bold")
    for b, g in parts:
        roll, x0 = len(b) > 10, x
        if roll:  # 速くなるくり返し。初めの音から、間隔をだんだん狭く書く
            xs, w = [x + 0.1], 0.62
            while len(xs) < 14:
                xs.append(xs[-1] + w)
                w = max(w * 0.88, 0.25)
            top = y + 8 * H + 0.05
            for i, q in enumerate(xs):
                yy = head(q, y, 5 if i % 2 == 0 else 4, DARK, False, 0.85)
                ax.plot([q + 0.13, q + 0.13], [yy, top + 0.3], color=DARK, lw=1.3)
            a, c = xs[0] + 0.13, xs[-1] + 0.13
            ax.add_patch(Polygon([(a, top + 0.3), (c, top + 0.3), (c, top + 0.22), (a, top + 0.26)], color=DARK))
            for d in (0.14, 0.28):  # 扇のように広がる線
                ax.add_patch(Polygon([(a, top + 0.28), (c, top + 0.3 - d), (c, top + 0.22 - d)], color=DARK))
            ax.text((a + c) / 2, y - 0.95, "「ファ ミ」をくり返し、だんだん速く", ha="center", va="center", fontsize=12.5, color=DARK)
            x = c + 0.25
        else:
            for s, d in b:
                wd = max(d * k, 0.62)
                yy = head(x + 0.1, y, s, "#222")
                if wd > 0.65:
                    ax.plot([x + 0.32, x + wd - 0.1], [yy, yy], color=GREEN, lw=5, solid_capstyle="butt", zorder=4)
                x += wd
        yb = y + 2.15
        ax.plot([x0 - 0.1, x0 - 0.1, x - 0.1, x - 0.1], [yb - 0.14, yb, yb, yb - 0.14], color="#555", lw=1.3)
        ax.text((x0 + x) / 2 - 0.1, yb + 0.22, "一息", ha="center", va="center", fontsize=12, color="#333")
        if g:
            wg = max(g * k, 1.05)
            ax.add_patch(plt.Rectangle((x, y - 0.2), wg - 0.1, 8 * H + 0.4, facecolor=RED, alpha=0.13, lw=0))
            ax.text(x + wg / 2 - 0.05, y + 4 * H, f"間\n{g:g}秒", ha="center", va="center", fontsize=13, color=RED, fontweight="bold")
            x += wg
    for i in range(5):
        ax.plot([-0.5, x], [y + 2 * i * H] * 2, color="#888", lw=1, zorder=1)
    ax.text(-0.02, y - 0.12, "\U0001D11E", fontproperties=CLEF, fontsize=88, ha="center", va="baseline")
    print(lab, round(x, 1))
ax.text(-1.6, 0.25, "緑の線 = 音をのばす。線が長いほど、長くのばす(正確な秒数は決めない)　　赤 = 間。秒数で決める　　くり返しの音符の数は、省いてある", fontsize=13)
ax.set_xlim(-1.7, 23.4), ax.set_ylim(0, 14.3), ax.axis("off")
fig.savefig(f"{out}/ex22-拍子のない楽譜.png", dpi=120, bbox_inches="tight")
plan_b(out, ("ex23-完成の形", "ex24-完成の音"), "完成の形　モチーフを3回。だんだん速くなり、長い間の後に「ソ」をのばす")
for e in ("wav", "mp3"):  # 息の音は乱数で作るので、聴き比べた音をそのまま使う
    shutil.copy(f"{out}/ex19-案B-序破急で作るの音.{e}", f"{out}/ex24-完成の音.{e}")
