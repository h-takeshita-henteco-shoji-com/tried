"""段階3-8(#217): ドラムセット1台の中で、変拍子とポリメーターを組む例。どちらも、この回のために作った型。

上: 変拍子。全部の楽器が8分の7拍子(2・2・3)。バスドラムが1番目と5番目、スネアが3番目、ハイハットが全部
下: ポリメーター。手(ハイハットとスネア)は4分の4拍子、足(バスドラム)は8分音符5つでひと回り。8と5の最小公倍数の40(5小節)でそろう
ex22-ドラムセットの中の変拍子、ex23-ドラムセットの中の変拍子の音: 7拍子を6小節 → 手だけ2小節 → 足だけ(8分音符20個) → 手と足を10小節(そろう所で鐘)
使い方: python s3_8_drumset.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track
from s3_8_all_sounds import CHIME
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN = "#e08a00", "#2f8f4e"
K5 = (0, 2, 3)  # 足の型。8分音符5つの中の、打つ所

fig, axs = plt.subplots(2, 1, figsize=(16, 9.4), height_ratios=(1, 1.15))
ax = axs[0]
ax.text(0, 4.45, "変拍子　手も足も、8分の7拍子(2・2・3)", fontsize=15.5, fontweight="bold")
for b in range(3):
    for i in range(7):
        x = b * 7.35 + i
        ax.text(x + 0.5, 3.75, str(i + 1), ha="center", fontsize=12.5, color=RED if i in (0, 2, 4) else "#777", fontweight="bold" if i in (0, 2, 4) else None)
        for y, hit, c in ((2.7, True, "#888888"), (1.7, i == 2 or i == 6, ORANGE), (0.7, i in (0, 4), DARK)):
            ax.add_patch(Rectangle((x + 0.04, y), 0.92, 0.72, facecolor=c if hit else "#f1f1f1"))
for y, t in ((3.06, "ハイハット(手)"), (2.06, "スネア(手)"), (1.06, "バスドラム(足)")):
    ax.text(-0.25, y, t, ha="right", va="center", fontsize=13)
ax.text(0, 0.2, "3小節分。赤い数字が、まとまりの頭。手と足の小節は、同じ長さ", fontsize=13)
ax.set_xlim(-4.0, 22.2), ax.set_ylim(0, 4.9), ax.axis("off")

ax = axs[1]
ax.text(0, 4.75, "ポリメーター　手は4分の4拍子、足は8分音符5つでひと回り", fontsize=15.5, fontweight="bold")
u = 22 / 40
for i in range(41):
    x = i * u
    if i < 40:
        for y, hit, c in ((2.9, i % 2 == 0, "#888888"), (1.95, i % 8 == 4, ORANGE)):
            ax.add_patch(Rectangle((x + 0.02, y), u - 0.04, 0.7, facecolor=c if hit else "#f1f1f1"))
        ax.add_patch(Rectangle((x + 0.02, 0.8), u - 0.04, 0.7, facecolor=(DARK if i // 5 % 2 == 0 else GREEN) if i % 5 in K5 else "#f1f1f1"))
    if i % 8 == 0:
        ax.plot([x, x], [1.85, 3.75], color="#111", lw=2)
        if i < 40:
            ax.text(x + 4 * u, 3.9, f"{i // 8 + 1}小節目", ha="center", fontsize=12.5, color="#333")
for i in range(8):
    ax.text((i * 5 + 2.5) * u, 0.42, f"{i + 1}回目", ha="center", fontsize=12.5, color=DARK if i % 2 == 0 else GREEN)
for x in (0, 22):
    ax.plot([x, x], [0.6, 4.25], color=RED, lw=2.6)
    ax.text(x, 4.35, "そろう", ha="center", fontsize=12.5, color=RED)
for y, t in ((3.25, "ハイハット(手)"), (2.3, "スネア(手)"), (1.15, "バスドラム(足)")):
    ax.text(-0.25, y, t, ha="right", va="center", fontsize=13)
ax.text(0, -0.1, "手の5小節と、足の8回が、同じ長さ(8分音符40個)", fontsize=13)
ax.set_xlim(-4.0, 22.6), ax.set_ylim(-0.3, 5.2), ax.axis("off")
fig.savefig(f"{out}/ex22-ドラムセットの中の変拍子.png", dpi=115, bbox_inches="tight")

t = Track(230)  # 1拍 = 8分音符1つ
at, mk = 0, [0]


def hands(a, n):
    for i in range(n * 8):
        if i % 2 == 0:
            t.add(HAT, a + i, 0.5)
        if i % 8 == 4:
            t.add(SNARE, a + i, 0.75)


def feet(a, n):
    for i in range(n):
        if i % 5 in K5:
            t.add(KICK, a + i, 1.0 if i % 5 == 0 else 0.75)


for b in range(6):
    for i in range(7):
        t.add(HAT, at + b * 7 + i, 0.5 if i in (0, 2, 4) else 0.28)
        if i in (0, 4):
            t.add(KICK, at + b * 7 + i, 1.0 if i == 0 else 0.8)
        if i in (2, 6):
            t.add(SNARE, at + b * 7 + i, 0.7 if i == 2 else 0.35)
t.add(KICK, 42, 1.0)
at = 46
mk.append(at), hands(at, 2)
at += 18
mk.append(at), feet(at, 20)
at += 22
mk.append(at), hands(at, 10), feet(at, 80)
for k in (0, 40, 80):
    t.add(CHIME, at + k, 0.4)
t.add(KICK, at + 80, 1.0)
print([round(m * t.beat, 1) for m in mk], "そろう", [round((at + k) * t.beat, 1) for k in (0, 40, 80)])
t.save(f"{out}/ex23-ドラムセットの中の変拍子の音.wav")
