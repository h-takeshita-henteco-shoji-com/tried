"""段階5-0(#261)の座学: 鍵盤そのものを螺旋に曲げて、調を形として見る。

鍵盤の1つ1つの鍵を、半音ごとに30度の扇形にして、外へ広がる螺旋に並べる(1周 ＝ 1オクターブ、2オクターブ分)。
白鍵は帯の幅いっぱいの扇形、黒鍵は外側に寄せた短い扇形(鍵盤の奥にある黒鍵に当たる)。
調の音を青で塗り、主音を濃い青、ハ長調から入れ替わった音を赤で塗る。中央の円に、調の7音を結んだ形を描く。
ex17-螺旋の鍵盤と調の形: ハ長調、ト長調(形を5度ぶん回したもの)、イ短調(ハ長調と同じ形で、主音だけが違う)、
  ハ短調(主音はハ長調と同じで、形が違う)
使い方: python s5_0_spiral.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Polygon

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

NAMES = ["ド", "ド♯", "レ", "ミ♭", "ミ", "ファ", "ファ♯", "ソ", "ラ♭", "ラ", "シ♭", "シ"]
SHARPN = {6: "ファ♯"}
BLACK = {1, 3, 6, 8, 10}
SCALE_W, SCALE_B, TON, RED = "#9ecbff", "#2f6fd0", "#1f3f8f", "#d00000"
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
R0, PITCH, WIDTH = 2.3, 1.15, 1.05  # 螺旋の始めの半径、1周で広がる幅、帯の幅


def rad(t):
    return R0 + PITCH * t / 12


def theta(t):
    return np.deg2rad(90 - 30 * t)  # ドを真上に置き、右回りに半音ずつ


def wedge(s, r_lo, r_hi, n=12):
    """半音 s の扇形(角度は s-0.5 から s+0.5)。r_lo, r_hi は帯の中の位置(0 ＝ 内側、1 ＝ 外側)。"""
    ts = np.linspace(s - 0.5, s + 0.5, n)
    inner = [((rad(t) + r_lo * WIDTH) * np.cos(theta(t)), (rad(t) + r_lo * WIDTH) * np.sin(theta(t))) for t in ts]
    outer = [((rad(t) + r_hi * WIDTH) * np.cos(theta(t)), (rad(t) + r_hi * WIDTH) * np.sin(theta(t))) for t in ts[::-1]]
    return inner + outer


def panel(ax, tonic, steps, title, new=(), names=None):
    names = names or {}
    scale = {(tonic + s) % 12 for s in steps}
    for s in range(24):
        pc = s % 12
        if pc == tonic:
            col = TON
        elif pc in new:
            col = RED
        elif pc in scale:
            col = SCALE_B if pc in BLACK else SCALE_W
        else:
            col = "#222" if pc in BLACK else "white"
        if pc in BLACK:
            ax.add_patch(Polygon(wedge(s, 0.0, 0.42), closed=True, facecolor="#eeeeee", edgecolor="#999", lw=0.6))
            ax.add_patch(Polygon(wedge(s, 0.42, 1.0), closed=True, facecolor=col, edgecolor="#333", lw=1))
            r_text = 0.72
        else:
            ax.add_patch(Polygon(wedge(s, 0.0, 1.0), closed=True, facecolor=col, edgecolor="#333", lw=1))
            r_text = 0.45
        rr = rad(s) + r_text * WIDTH
        dark = col in (TON, RED, SCALE_B, "#222")
        ax.text(rr * np.cos(theta(s)), rr * np.sin(theta(s)), names.get(pc, NAMES[pc]), ha="center", va="center",
                fontsize=7.5 if pc in BLACK else 8.5, color="white" if dark else "#000",
                fontweight="bold" if pc == tonic else "normal")
    # 中央の円に、調の形
    pts = sorted(scale, key=lambda p: (p - tonic) % 12)
    xs = [1.5 * np.cos(theta(p)) for p in pts] + [1.5 * np.cos(theta(pts[0]))]
    ys = [1.5 * np.sin(theta(p)) for p in pts] + [1.5 * np.sin(theta(pts[0]))]
    c = np.linspace(0, 2 * np.pi, 100)
    ax.plot(1.5 * np.cos(c), 1.5 * np.sin(c), color="#bbb", lw=0.8)
    ax.fill(xs, ys, color="#9ecbff", alpha=0.5)
    ax.plot(xs, ys, color="#2f6fd0", lw=1.5)
    ax.scatter([1.5 * np.cos(theta(tonic))], [1.5 * np.sin(theta(tonic))], s=80, color=TON, zorder=3)
    ax.set_title(title, fontsize=11)
    lim = R0 + PITCH * 2 + WIDTH + 0.3
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")


fig, axes = plt.subplots(2, 2, figsize=(12, 12.6))
panel(axes[0][0], 0, MAJ, "ハ長調: 白鍵の7音。中央 ＝ 7音を結んだ形")
panel(axes[0][1], 7, MAJ, "ト長調: ハ長調の形を、右へ7つ(5度)回したもの\nファ の白鍵が外れ、ファ♯ の黒鍵が入る(赤)", new=(6,), names=SHARPN)
panel(axes[1][0], 9, MIN, "イ短調(ハ長調の平行調): 7音も形もハ長調と同じ\n濃い青の主音(中心の音)だけが、ド から ラ へ移る")
panel(axes[1][1], 0, MIN, "ハ短調(ハ長調の同主調): 主音はハ長調と同じ ド\nミ ラ シ が1つずつ左へ(半音下の黒鍵へ)動き、形が変わる", new=(3, 8, 10))
fig.text(0.5, 0.022, "鍵盤を螺旋に曲げた図(2オクターブ。内側が低い音)。白鍵 ＝ 幅いっぱいの扇形、黒鍵 ＝ 外側の短い扇形。濃い青 ＝ 主音、青 ＝ 調の音、赤 ＝ ハ長調から入れ替わった音",
         ha="center", fontsize=9.5)
fig.text(0.5, 0.002, "調を移す(移調) ＝ 形をそのまま回す。平行調 ＝ 同じ形で主音の位置だけを変える。同主調 ＝ 主音を固定して形を変える",
         ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex17-螺旋の鍵盤と調の形.png", dpi=120)
plt.close(fig)
print("ok")
