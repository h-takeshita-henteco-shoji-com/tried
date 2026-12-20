"""段階1-2(#197): ピタゴラス音律のレ(9/8)とミ(81/64)ができる道すじを、鍵盤の上の矢印で描く。

ド4(261.6Hz)から、5度上(×3/2)へ跳ぶ矢印と、1オクターブ下(÷2)へ戻る矢印を順に描く。
  レ: ド4 →(×3/2) ソ4 →(×3/2) レ5(9/4) →(÷2) レ4(9/8)
  ミ: ド4 → ソ4 → レ5 → ラ5 → ミ6(81/16) →(÷2) ミ5 →(÷2) ミ4(81/64)

ex09-レとミの作り方: 上下2段の図

使い方: python s1_2_fifths_keyboard.py <出力フォルダ>
"""
import sys
from fractions import Fraction as Fr

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
WHITE_NAMES = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
WHITE_SEMI = [0, 2, 4, 5, 7, 9, 11]
BLACK_SEMI = [1, 3, 6, 8, 10]
ORANGE, BLUE, RED = "#e07b00", "#1f5fbf", "#d00000"


def white_x(semi):
    """半音の番号(ド4=0)から白鍵の中心の x を返す(白鍵の幅1)。"""
    o, r = divmod(semi, 12)
    return o * 7 + WHITE_SEMI.index(r) + 0.5


def keyboard(ax, octaves):
    for o in range(octaves):
        for i, n in enumerate(WHITE_NAMES):
            x = o * 7 + i
            ax.add_patch(Rectangle((x, 0), 1, 4, facecolor="white", edgecolor="black", lw=1))
            ax.text(x + 0.5, 0.3, f"{n}{4 + o}", ha="center", fontsize=8)
        for b in BLACK_SEMI:
            x = o * 7 + [0.65, 1.75, 3.6, 4.7, 5.8][BLACK_SEMI.index(b)]
            ax.add_patch(Rectangle((x, 1.6), 0.6, 2.4, facecolor="#333333", edgecolor="black"))
    ax.add_patch(Rectangle((octaves * 7, 0), 1, 4, facecolor="white", edgecolor="black", lw=1))
    ax.text(octaves * 7 + 0.5, 0.3, f"ド{4 + octaves}", ha="center", fontsize=8)


def path(ax, steps, title):
    """steps は (半音の番号, 比, 説明) の並び。5度上の矢印は鍵盤の上、オクターブ下の矢印は鍵盤の下に描く。"""
    keyboard(ax, 3)
    for i, (semi, r, lab) in enumerate(steps):
        x = white_x(semi)
        last = i == len(steps) - 1
        ax.add_patch(Rectangle((x - 0.45, 0.8), 0.9, 0.6, facecolor="#b3d1ff" if last else "#ffe0b3", edgecolor="none"))
        frac = f"{r.numerator}/{r.denominator}" if r.denominator > 1 else f"{r.numerator}"
        ax.text(x, 4.3 + (0.9 if i % 2 else 0), f"{frac}  {C4 * float(r):.0f}Hz", ha="center", fontsize=9,
                color=BLUE if last else "black", fontweight="bold" if last else None)
        if i:
            px = white_x(steps[i - 1][0])
            up = semi > steps[i - 1][0]
            if up:
                ax.add_patch(FancyArrowPatch((px, 6.3), (x, 6.3), connectionstyle="arc3,rad=-0.3", arrowstyle="-|>",
                                             mutation_scale=14, color=ORANGE, lw=2))
                ax.text((px + x) / 2, 6.3 + abs(x - px) * 0.27 + 0.2, f"{i}. {lab}", ha="center", fontsize=10, color=ORANGE)
            else:
                ax.add_patch(FancyArrowPatch((px, -0.3), (x, -0.3), connectionstyle="arc3,rad=-0.3", arrowstyle="-|>",
                                             mutation_scale=14, color=RED, lw=2))
                ax.text((px + x) / 2, -0.3 - abs(x - px) * 0.27 - 0.9, f"{i}. {lab}", ha="center", fontsize=10, color=RED)
    ax.set_xlim(-0.5, 22.5)
    ax.set_ylim(-5.2, 10.5)
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=13)


fig, axes = plt.subplots(2, 1, figsize=(14, 10))
path(axes[0], [(0, Fr(1), ""), (7, Fr(3, 2), "5度上 ×3/2"), (14, Fr(9, 4), "5度上 ×3/2"), (2, Fr(9, 8), "1オクターブ下 ÷2")],
     "レの作り方: ド →(5度上)→ ソ →(5度上)→ 上のレ(9/4)→(1オクターブ下)→ レ = 9/8")
path(axes[1], [(0, Fr(1), ""), (7, Fr(3, 2), "5度上 ×3/2"), (14, Fr(9, 4), "5度上 ×3/2"), (21, Fr(27, 8), "5度上 ×3/2"), (28, Fr(81, 16), "5度上 ×3/2"),
               (16, Fr(81, 32), "1オクターブ下 ÷2"), (4, Fr(81, 64), "1オクターブ下 ÷2")],
     "ミの作り方: 5度上(×3/2)を4回 → 1オクターブ下(÷2)を2回 → ミ = 81/64")
for a in axes:
    pass
fig.text(0.5, 0.01, "橙の矢印＝5度上(周波数×3/2)　赤の矢印＝1オクターブ下(周波数÷2)　青＝できた音。鍵盤の上の数字は、ド4 に対する比と周波数",
         ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex09-レとミの作り方.png", dpi=120)
print("ok")
