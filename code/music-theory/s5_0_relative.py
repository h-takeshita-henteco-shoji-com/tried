"""段階5-0(#261)の座学: 平行調と同主調を、手順を分けて図と音にする。

ex09-平行調の作り方: 手順1 白鍵の7音を決める → 手順2 中心(主音)をドに置く(ハ長調)/ラに置く(イ短調)。
  7音を主音から並べ直し、隣の音との幅(全・半)が変わることを示す
ex10-同主調の作り方: 手順1 主音をドに決める → 手順2 長音階(ハ長調)→ 手順3 ミ ラ シ を半音下げる(ハ短調)
ex11-平行調の音: 白鍵だけで、モチーフを主音ドで(低いドを鳴らし続け、ドで終わる)→ 主音ラで(低いラを鳴らし続け、ラで終わる)
ex12-同主調の音: 低いドを鳴らし続けて、モチーフをハ長調 → ハ短調(ミ → ミ♭)。続けて、音階をハ長調 → ハ短調
音はすべて12平均律
使い方: python s5_0_relative.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
BLUE, TON, RED = "#9ecbff", "#4a7fd6", "#d00000"
NM = {0: "ド", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 7: "ソ", 8: "ラ♭", 9: "ラ", 10: "シ♭", 11: "シ"}


def ladder(ax, notes, tonic_name, title, changed=()):
    """主音から1オクターブ上までの音を、横に並べた箱で描き、隣との幅を書く。notes は主音からの半音の数。"""
    for k, s in enumerate(notes):
        col = TON if k in (0, len(notes) - 1) else (RED if s in changed else BLUE)
        ax.add_patch(Rectangle((k * 1.3, 0), 1.0, 0.8, facecolor=col, edgecolor="#333", alpha=0.9 if s in changed else 1))
        ax.text(k * 1.3 + 0.5, 0.4, names(notes, tonic_name)[k], ha="center", va="center", fontsize=11,
                color="white" if k in (0, len(notes) - 1) or s in changed else "#000")
    for k in range(len(notes) - 1):
        d = notes[k + 1] - notes[k]
        ax.text(k * 1.3 + 1.15, 1.05, "全" if d == 2 else "半", ha="center", fontsize=11,
                color=RED if d == 1 else "#333", fontweight="bold" if d == 1 else "normal")
    ax.text(-0.1, 1.55, title, fontsize=11)
    ax.set_xlim(-0.3, 10.6)
    ax.set_ylim(-0.3, 2.0)
    ax.axis("off")


def names(notes, tonic_name):
    base = {"ド": 0, "ラ": 9}[tonic_name]
    return [NM[(base + s) % 12] for s in notes]


MAJ = [0, 2, 4, 5, 7, 9, 11, 12]
MIN = [0, 2, 3, 5, 7, 8, 10, 12]

# ---- ex09 平行調 ----
fig, axes = plt.subplots(4, 1, figsize=(10, 8))
ax = axes[0]
for k, n in enumerate(["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]):
    ax.add_patch(Rectangle((k * 1.3, 0), 1.0, 0.8, facecolor="white", edgecolor="#333"))
    ax.text(k * 1.3 + 0.5, 0.4, n, ha="center", va="center", fontsize=11)
ax.text(-0.1, 1.2, "手順1  ピアノの白鍵の7音を使うと決める(まだ中心はない)", fontsize=11)
ax.set_xlim(-0.3, 10.6)
ax.set_ylim(-0.3, 1.7)
ax.axis("off")
ladder(axes[1], MAJ, "ド", "手順2a  ドを中心(主音)にして並べる → ハ長調。並びは 全 全 半 全 全 全 半")
ladder(axes[2], MIN, "ラ", "手順2b  ラを中心(主音)にして並べる → イ短調。並びは 全 半 全 全 半 全 全")
axes[3].axis("off")
axes[3].text(0, 0.75, "ハ長調とイ短調は、使う7音が同じ(調号も同じで、♯も♭もない)。違うのは、どの音を中心にするかだけ", fontsize=11)
axes[3].text(0, 0.35, "このような長調と短調の組を「平行調」と呼ぶ。中心をどこに置くかで、半の位置が変わり、明るさが変わる", fontsize=11)
axes[3].set_xlim(0, 10)
axes[3].set_ylim(0, 1)
fig.text(0.5, 0.01, "濃い青 ＝ 主音(中心の音)。赤い「半」＝ 半音。中心の音は、低く鳴らし続ける音と、最後に止まる音で聞き手に伝わる",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex09-平行調の作り方.png", dpi=120)
plt.close(fig)

# ---- ex10 同主調 ----
fig, axes = plt.subplots(4, 1, figsize=(10, 8))
ax = axes[0]
ax.add_patch(Rectangle((0, 0), 1.0, 0.8, facecolor=TON, edgecolor="#333"))
ax.text(0.5, 0.4, "ド", ha="center", va="center", fontsize=11, color="white")
ax.text(-0.1, 1.2, "手順1  中心(主音)をドに決める", fontsize=11)
ax.set_xlim(-0.3, 10.6)
ax.set_ylim(-0.3, 1.7)
ax.axis("off")
ladder(axes[1], MAJ, "ド", "手順2  長音階の並び(全 全 半 全 全 全 半)で7音を選ぶ → ハ長調")
ladder(axes[2], MIN, "ド", "手順3  短音階の並び(全 半 全 全 半 全 全)で選び直す → ハ短調。ミ ラ シ が半音下がる(赤)", changed=(3, 8, 10))
axes[3].axis("off")
axes[3].text(0, 0.75, "ハ長調とハ短調は、中心の音(ド)が同じで、3つの音が違う。このような長調と短調の組を「同主調」と呼ぶ", fontsize=11)
axes[3].text(0, 0.35, "平行調(中心が違い、音が同じ)と、同主調(中心が同じで、音が違う)は、逆の関係", fontsize=11)
axes[3].set_xlim(0, 10)
axes[3].set_ylim(0, 1)
fig.text(0.5, 0.01, "濃い青 ＝ 主音。赤い箱 ＝ 長調から半音下がった音", ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex10-同主調の作り方.png", dpi=120)
plt.close(fig)


# ---- 音 ----
def tone(semi, sec, amp=0.55):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (semi / 12)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.06)


def play(seq, drone, step=0.42):
    mel = np.concatenate([tone(s, d * step) for s, d in seq])
    dr = tone(drone - 12, len(mel) / RATE + 0.6, 0.28)
    dr[:len(mel)] += mel
    return dr


gap = np.zeros(int(RATE * 0.8))
# モチーフ ド ソ ファ ミ レ ファ ミ ソ に、主音で終わる ソ ファ ミ レ ド を足す(白鍵だけ)
C_MOTIF = [(0, 1), (7, 1), (5, 1), (4, 1), (2, 1), (5, 1), (4, 1), (7, 1), (5, 1), (4, 1), (2, 1), (0, 3)]
# 同じ形を、白鍵の中でラから始める(高さは白鍵の上を同じ段数だけ動く)
WHITE = [0, 2, 4, 5, 7, 9, 11]


def shift_white(semi, steps):
    o, s = divmod(semi, 12)
    i = WHITE.index(s) + steps
    return WHITE[i % 7] + 12 * (o + i // 7)


A_MOTIF = [(shift_white(s, -2), d) for s, d in C_MOTIF]  # 白鍵2つ下 ＝ ラから
w = f"{out}/ex11-平行調の音.wav"
_save(w, np.concatenate([play(C_MOTIF, 0), gap, play(A_MOTIF, -3), gap]), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

C_MINOR = [(3 if s == 4 else s, d) for s, d in C_MOTIF]  # ミ → ミ♭(モチーフにラとシはない)
scale_up = [(s, 1) for s in MAJ]
scale_min = [(s, 1) for s in MIN]
w = f"{out}/ex12-同主調の音.wav"
_save(w, np.concatenate([play(C_MOTIF, 0), gap, play(C_MINOR, 0), gap, play(scale_up, 0), gap, play(scale_min, 0), gap]), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("A_MOTIF", A_MOTIF)
print("ok")
