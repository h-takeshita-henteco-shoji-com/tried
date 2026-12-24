"""段階5-0(#261)の座学: 導音と3つの短音階を、手順を分けて図と音にする。

ex13-導音を作る手順: 手順1 ハ長調の終わり(シ → ド が半音)→ 手順2 イ短調の終わり(ソ → ラ が全音)
  → 手順3 ソを ソ♯ に上げる(和声的短音階。ソ♯ → ラ が半音)→ 手順4 ファ → ソ♯ が半音3つに開く
  → 手順5 ファも ファ♯ に上げる(旋律的短音階の上り)
ex14-導音の音: 1本の旋律で、終わり方を比べる。最後の音(主音)の前に0.8秒の間を置く。低い主音を鳴らし続けて、
  ハ長調 ミ レ シ ド(シ → ド が半音)→ イ短調 ド シ ソ ラ(ソ → ラ が全音)→ イ短調 ド シ ソ♯ ラ(ソ♯ → ラ が半音)
  → イ短調 ミ ファ ソ♯ ラ(ファ → ソ♯ の跳び)→ イ短調 ミ ファ♯ ソ♯ ラ(旋律的短音階)
音はすべて12平均律
使い方: python s5_0_leading.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
BLUE, TON, RED, PUR = "#9ecbff", "#4a7fd6", "#d00000", "#8a2be2"


def row(ax, notes, title, changed=()):
    """notes: [(名前, 主音から上の半音の数)]。最後の2音のあいだと、変えた音を強調する。"""
    for k, (n, s) in enumerate(notes):
        col = TON if k in (0, len(notes) - 1) else (RED if n in changed else BLUE)
        ax.add_patch(Rectangle((k * 1.3, 0), 1.0, 0.8, facecolor=col, edgecolor="#333"))
        ax.text(k * 1.3 + 0.5, 0.4, n, ha="center", va="center", fontsize=11,
                color="white" if col in (TON, RED) else "#000")
    for k in range(len(notes) - 1):
        d = notes[k + 1][1] - notes[k][1]
        lab, col = {1: ("半", RED), 2: ("全", "#333"), 3: ("半音3つ", PUR)}[d]
        ax.text(k * 1.3 + 1.15, 1.05, lab, ha="center", fontsize=10.5, color=col,
                fontweight="normal" if d == 2 else "bold")
    ax.text(-0.1, 1.55, title, fontsize=11)
    ax.set_xlim(-0.3, 10.6)
    ax.set_ylim(-0.3, 2.0)
    ax.axis("off")


C_MAJ = [("ド", 0), ("レ", 2), ("ミ", 4), ("ファ", 5), ("ソ", 7), ("ラ", 9), ("シ", 11), ("ド", 12)]
A_NAT = [("ラ", 0), ("シ", 2), ("ド", 3), ("レ", 5), ("ミ", 7), ("ファ", 8), ("ソ", 10), ("ラ", 12)]
A_HAR = A_NAT[:6] + [("ソ♯", 11), ("ラ", 12)]
A_MEL = A_NAT[:5] + [("ファ♯", 9), ("ソ♯", 11), ("ラ", 12)]
fig, axes = plt.subplots(4, 1, figsize=(10, 8.6))
row(axes[0], C_MAJ, "手順1  ハ長調: 最後の シ → ド は半音。半音で主音に着くので、終わった感じが強い。シを「導音」と呼ぶ")
row(axes[1], A_NAT, "手順2  イ短調(自然的短音階): 最後の ソ → ラ は全音。主音へ引っぱる力が弱い")
row(axes[2], A_HAR, "手順3  ソを半音上げて ソ♯ に(和声的短音階)。ソ♯ → ラ が半音になり、導音ができる。ただし ファ → ソ♯ が半音3つに開く",
    changed=("ソ♯",))
row(axes[3], A_MEL, "手順4  ファも半音上げて ファ♯ に(旋律的短音階の上り)。半音3つの跳びが消える。下りでは元の ファ と ソ に戻す",
    changed=("ファ♯", "ソ♯"))
fig.text(0.5, 0.01, "濃い青 ＝ 主音。赤い箱 ＝ 半音上げた音。紫 ＝ 半音3つ(増2度)。和声的 ＝ 和音のため、旋律的 ＝ 旋律を歌いやすくするため",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex13-導音を作る手順.png", dpi=120)
plt.close(fig)


def tone(semi, sec, amp=0.55):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (semi / 12)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.06)


PAUSE = 0.8  # 最後の音(主音)の前に置く間(秒)。導音のあとで、主音を待つ感じを聞くため


def phrase(semis, tonic, step=0.5):
    notes = [tone(s, step * (2.5 if i == len(semis) - 1 else 1)) for i, s in enumerate(semis)]
    notes.insert(len(notes) - 1, np.zeros(int(RATE * PAUSE)))
    mel = np.concatenate(notes)
    dr = tone(tonic - 12, len(mel) / RATE + 0.5, 0.28)
    dr[:len(mel)] += mel
    return dr


A = -3  # A3
gap = np.zeros(int(RATE * 0.9))
parts = [
    phrase([4, 2, -1, 0], 0),                 # ミ レ シ ド
    phrase([A + 3, A + 2, A - 2, A], A),            # ド シ ソ ラ(ソ は ラ の全音下)
    phrase([A + 3, A + 2, A - 1, A], A),      # ド シ ソ♯ ラ
    phrase([A - 5, A - 4, A - 1, A], A),      # ミ ファ ソ♯ ラ
    phrase([A - 5, A - 3, A - 1, A], A),      # ミ ファ♯ ソ♯ ラ
]
y = []
for p in parts:
    y += [p, gap]
w = f"{out}/ex14-導音の音.wav"
_save(w, np.concatenate(y), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
