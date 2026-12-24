"""段階5-0(#261)の座学: 調、主音、長調と短調、平行調と同主調、3つの短音階、導音、調号と5度圏。

ex01-長音階と短音階の並び: 鍵盤の上で、ハ長調(全全半全全全半)、イ短調(全半全全半全全)、ハ短調を示す
ex02-平行調と同主調: ハ長調とイ短調(同じ7音、主音が違う)、ハ長調とハ短調(主音が同じ、3音が違う)
ex03-3つの短音階: イ短調の自然的短音階、和声的短音階(ソ♯ ＝ 導音)、旋律的短音階(上りはファ♯とソ♯、下りは自然的)
ex04-5度圏と調号: 外側に長調、内側に平行調の短調、調号の♯と♭の数
ex05-音階の音: 低い主音を鳴らし続けて、ハ長調 → イ短調(自然的)→ イ短調(和声的)→ イ短調(旋律的、上りと下り)
ex06-導音のある終止とない終止: イ短調で、ミ ソ シ → ラ ド ミ(導音なし)と、ミ ソ♯ シ → ラ ド ミ(導音あり)を2回ずつ
ex07-エリーゼのためにの調: 小ロンド形式 A B A C A と、各部分の調(Wikipedia「Für Elise」英語版による)
音はすべて12平均律
使い方: python s5_0_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Wedge

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
NAME = {0: "ド", 1: "ド♯", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 6: "ファ♯", 7: "ソ", 8: "ソ♯/ラ♭", 9: "ラ", 10: "シ♭", 11: "シ"}
FLAT = {1: "レ♭", 3: "ミ♭", 6: "ソ♭", 8: "ラ♭", 10: "シ♭"}
SHARP = {1: "ド♯", 3: "レ♯", 6: "ファ♯", 8: "ソ♯", 10: "ラ♯"}
BLUE, TON, RED = "#9ecbff", "#4a7fd6", "#d00000"


def wpos(semi):
    """鍵盤の上の x 座標(白鍵 ＝ 幅1)。semi は C4 からの半音の数。"""
    o, s = divmod(semi, 12)
    if s in WHITE:
        return o * 7 + WHITE.index(s) + 0.5
    return o * 7 + WHITE.index(s - 1) + 1.0


def keyboard(ax, notes, tonic, n_oct=2, label=None, names=None):
    """notes: 鳴らす音(C4 からの半音)。tonic: 主音。隣の音との幅(全/半/増2)を上に書く。"""
    names = names or {}
    hi = set(notes)
    for i in range(7 * n_oct + 1):
        semi = (i // 7) * 12 + WHITE[i % 7]
        col = TON if semi in (tonic, tonic + 12) else (BLUE if semi in hi else "white")
        ax.add_patch(Rectangle((i, 0), 1, 3, facecolor=col, edgecolor="#333", zorder=1))
        ax.text(i + 0.5, 0.25, WN[i % 7], ha="center", fontsize=10, zorder=3)
    for i in range(7 * n_oct):
        if i % 7 in (0, 1, 3, 4, 5):
            semi = (i // 7) * 12 + WHITE[i % 7] + 1
            col = TON if semi in (tonic, tonic + 12) else (BLUE if semi in hi else "#222")
            ax.add_patch(Rectangle((i + 0.7, 1.2), 0.6, 1.8, facecolor=col, edgecolor="#333", zorder=2))
            if semi in hi:
                ax.text(i + 1.0, 1.4, names.get(semi % 12, NAME[semi % 12]), ha="center", fontsize=8, zorder=4)
    seq = sorted(notes)
    for a, b in zip(seq, seq[1:]):
        d = b - a
        lab, col = {1: ("半", RED), 2: ("全", "#333"), 3: ("増2度", "#8a2be2")}.get(d, (str(d), "#333"))
        x = (wpos(a) + wpos(b)) / 2
        ax.text(x, 3.3, lab, ha="center", fontsize=10, color=col, fontweight="bold" if d != 2 else "normal")
    ax.set_xlim(-0.2, 7 * n_oct + 1.2)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    if label:
        ax.set_title(label, loc="left", fontsize=11)


# ---- ex01 長音階と短音階の並び ----
MAJ = [0, 2, 4, 5, 7, 9, 11, 12]
NMIN = [0, 2, 3, 5, 7, 8, 10, 12]
fig, axes = plt.subplots(3, 1, figsize=(11, 8.5))
keyboard(axes[0], MAJ, 0, label="ハ長調(主音ド)。長音階 ＝ 全 全 半 全 全 全 半")
keyboard(axes[1], [9 + x for x in NMIN], 9, label="イ短調(主音ラ)。短音階(自然的)＝ 全 半 全 全 半 全 全", n_oct=3)
keyboard(axes[2], NMIN, 0, label="ハ短調(主音ド)。並びはイ短調と同じ", names=FLAT)
fig.text(0.5, 0.01, "濃い青 ＝ 主音。薄い青 ＝ 音階の音。上の文字 ＝ 隣の音との幅(全 ＝ 全音、半音2つ。半 ＝ 半音)", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex01-長音階と短音階の並び.png", dpi=120)
plt.close(fig)

# ---- ex02 平行調と同主調 ----
fig, axes = plt.subplots(2, 2, figsize=(13, 6.2))
keyboard(axes[0][0], MAJ, 0, label="ハ長調", n_oct=2)
keyboard(axes[0][1], [9 + x for x in NMIN], 9, label="イ短調 ＝ ハ長調の平行調(同じ7音、調号も同じ。主音が違う)", n_oct=3)
keyboard(axes[1][0], MAJ, 0, label="ハ長調")
keyboard(axes[1][1], NMIN, 0, label="ハ短調 ＝ ハ長調の同主調(主音が同じ。ミ♭ ラ♭ シ♭ の3音が違う)", names=FLAT)
fig.text(0.5, 0.01, "英語では、平行調を relative key、同主調を parallel key と呼ぶ(日本語の「平行」と逆なので注意)", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex02-平行調と同主調.png", dpi=120)
plt.close(fig)

# ---- ex03 3つの短音階 ----
A = 9
NAT = [A + x for x in NMIN]
HAR = [A + x for x in [0, 2, 3, 5, 7, 8, 11, 12]]
MEL = [A + x for x in [0, 2, 3, 5, 7, 9, 11, 12]]
fig, axes = plt.subplots(3, 1, figsize=(12, 8.5))
keyboard(axes[0], NAT, A, n_oct=3, label="自然的短音階: シ → ラ が全音(主音へ向かう力が弱い)")
keyboard(axes[1], HAR, A, n_oct=3, label="和声的短音階: ソ を ソ♯ に上げる。ソ♯ → ラ が半音(導音)。ファ → ソ♯ が増2度(半音3つ)", names=SHARP)
keyboard(axes[2], MEL, A, n_oct=3, label="旋律的短音階(上り): ファ♯ と ソ♯ に上げ、増2度をなくす。下りは自然的短音階に戻す", names=SHARP)
fig.text(0.5, 0.01, "導音 ＝ 主音の半音下の音。主音へ半音で進むので、終わった感じ(終止)を強める", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex03-3つの短音階.png", dpi=120)
plt.close(fig)

# ---- ex04 5度圏と調号 ----
MAJORS = ["ハ", "ト", "ニ", "イ", "ホ", "ロ", "嬰ヘ/変ト", "変ニ", "変イ", "変ホ", "変ロ", "ヘ"]
MINORS = ["イ", "ホ", "ロ", "嬰ヘ", "嬰ハ", "嬰ト", "嬰ニ/変ホ", "変ロ", "ヘ", "ハ", "ト", "ニ"]
SIG = ["なし", "♯1", "♯2", "♯3", "♯4", "♯5", "♯6/♭6", "♭5", "♭4", "♭3", "♭2", "♭1"]
fig, ax = plt.subplots(figsize=(8.5, 8.5))
for k in range(12):
    ang = 90 - 30 * k
    for r0, r1, col in [(2.2, 3.2, "#cfe3ff"), (1.2, 2.2, "#ffe2b3")]:
        ax.add_patch(Wedge((0, 0), r1, ang - 15, ang + 15, width=r1 - r0, facecolor=col, edgecolor="white", lw=2))
    rad = np.deg2rad(ang)
    ax.text(2.7 * np.cos(rad), 2.7 * np.sin(rad), MAJORS[k] + "長調", ha="center", va="center", fontsize=9.5)
    ax.text(1.7 * np.cos(rad), 1.7 * np.sin(rad), MINORS[k] + "短調", ha="center", va="center", fontsize=8.5)
    ax.text(3.6 * np.cos(rad), 3.6 * np.sin(rad), SIG[k], ha="center", va="center", fontsize=10, color=RED)
ax.text(0, 0.25, "外 ＝ 長調", ha="center", fontsize=10)
ax.text(0, -0.15, "内 ＝ 平行調の短調", ha="center", fontsize=10)
ax.text(0, -0.55, "赤 ＝ 調号", ha="center", fontsize=10, color=RED)
ax.set_xlim(-4.2, 4.2)
ax.set_ylim(-4.4, 4.2)
ax.set_aspect("equal")
ax.axis("off")
fig.text(0.5, 0.02, "右回りに1つ進むと5度上の調で、♯が1つ増える(♯の順 ファ ド ソ レ ラ ミ シ)。左回りは♭が1つ増える(♭の順 シ ミ ラ レ ソ ド ファ)",
         ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex04-5度圏と調号.png", dpi=120)
plt.close(fig)


# ---- 音 ----
def tone(semi, sec, amp=0.5):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (semi / 12)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.06)


def run(seq, tonic, step=0.38):
    mel = np.concatenate([tone(s, step) for s in seq])
    dr = tone(tonic - 12, len(mel) / RATE + 0.5, 0.25)
    dr[:len(mel)] += mel
    return dr


gap = np.zeros(int(RATE * 0.6))
parts = [run(MAJ, 0), gap, run(NAT, A), gap, run(HAR, A), gap, run(MEL + NAT[::-1][1:], A), gap]
w = f"{out}/ex05-音階の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


def chord(semis, sec):
    return sum(tone(s, sec, 0.35) for s in semis)


no_lt = [chord([4, 7, 11], 1.2), chord([-3, 9, 12, 16], 2.0)]   # ミ ソ シ → ラ ド ミ
lt = [chord([4, 8, 11], 1.2), chord([-3, 9, 12, 16], 2.0)]      # ミ ソ♯ シ → ラ ド ミ
parts = no_lt + [gap] + lt + [gap] + no_lt + [gap] + lt
w = f"{out}/ex06-導音のある終止とない終止.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# ---- ex07 エリーゼのためにの調 ----
SECT = [("A", "イ短調", "#cfe3ff"), ("B", "ヘ長調 → ハ長調", "#ffe2b3"), ("A", "イ短調", "#cfe3ff"),
        ("C", "イ短調(低いラを鳴らし続ける)", "#d9f2d0"), ("A", "イ短調", "#cfe3ff")]
fig, ax = plt.subplots(figsize=(12, 2.8))
x = 0
for name, key, col in SECT:
    w_ = 3.2 if name != "A" else 2.2
    ax.add_patch(Rectangle((x + 0.05, 0), w_ - 0.1, 1, facecolor=col, edgecolor="#333"))
    ax.text(x + w_ / 2, 0.65, name, ha="center", fontsize=14, fontweight="bold")
    ax.text(x + w_ / 2, 0.3, key, ha="center", fontsize=9.5)
    x += w_
ax.text(x / 2, -0.35, "小ロンド形式 A B A C A。B はヘ長調(イ短調の6番目の音を主音にする調)で始まり、ハ長調(平行調)へ移る。C は主調のまま",
        ha="center", fontsize=9.5)
ax.set_xlim(-0.2, x + 0.2)
ax.set_ylim(-0.6, 1.2)
ax.axis("off")
fig.tight_layout()
fig.savefig(f"{out}/ex07-エリーゼのためにの調.png", dpi=120)
plt.close(fig)
print("ok")
