"""段階5-0(#261)の座学: 調号ができる手順を、鍵盤の図と音にする。

ex15-調号ができる手順: 長音階の並び(全全半全全全半)を、ド → ソ → レ と5度ずつ上の音から作る。
  そのたびに黒鍵が1つ増える(ファ♯、次に ド♯)。増えた音は、新しい調の導音(7番目の音)。
  逆に5度下のファから作ると、シ♭ が要る(4番目の音)
ex16-調号の音: ハ長調 → ト長調 → ニ長調 → ヘ長調 の音階を、低い主音を鳴らし続けて上る。どれも同じ並びに聞こえる
音はすべて12平均律
使い方: python s5_0_signature.py <出力フォルダ>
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
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
BLUE, TON, RED = "#9ecbff", "#4a7fd6", "#d00000"
MAJ = [0, 2, 4, 5, 7, 9, 11, 12]


def keyboard(ax, tonic, title, black_names):
    notes = {tonic + x for x in MAJ}
    for i in range(15):
        semi = (i // 7) * 12 + WHITE[i % 7]
        col = TON if semi in (tonic, tonic + 12) else (BLUE if semi in notes else "white")
        ax.add_patch(Rectangle((i, 0), 1, 3, facecolor=col, edgecolor="#333", zorder=1))
        ax.text(i + 0.5, 0.25, WN[i % 7], ha="center", fontsize=10, zorder=3)
    for i in range(14):
        if i % 7 in (0, 1, 3, 4, 5):
            semi = (i // 7) * 12 + WHITE[i % 7] + 1
            on = semi in notes
            ax.add_patch(Rectangle((i + 0.7, 1.2), 0.6, 1.8, facecolor=RED if on else "#222", edgecolor="#333", zorder=2))
            if on:
                ax.text(i + 1.0, 1.45, black_names[semi % 12], ha="center", fontsize=8.5, color="white", zorder=4)
    ax.set_xlim(-0.2, 15.2)
    ax.set_ylim(0, 3.9)
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=11)


SH = {1: "ド♯", 3: "レ♯", 6: "ファ♯", 8: "ソ♯", 10: "ラ♯"}
FL = {1: "レ♭", 3: "ミ♭", 6: "ソ♭", 8: "ラ♭", 10: "シ♭"}
fig, axes = plt.subplots(4, 1, figsize=(10.5, 10))
keyboard(axes[0], 0, "手順1  ドから長音階の並び(全全半全全全半)を作る → ハ長調。黒鍵は要らない(調号なし)", SH)
keyboard(axes[1], 7, "手順2  5度上のソから同じ並びを作る → ト長調。ファ を ファ♯ にしないと並びが合わない(調号 ♯1つ)", SH)
keyboard(axes[2], 2, "手順3  さらに5度上のレから → ニ長調。ファ♯ に加えて ド♯ が要る(調号 ♯2つ)", SH)
keyboard(axes[3], 5, "手順4  逆に5度下のファから → ヘ長調。シ を シ♭ にしないと並びが合わない(調号 ♭1つ)", FL)
fig.text(0.5, 0.035, "赤 ＝ 新しく要る黒鍵。♯で増える音は、その調の導音(7番目の音。ファ♯ はト長調の導音、ド♯ はニ長調の導音)",
         ha="center", fontsize=9.5)
fig.text(0.5, 0.01, "毎回 ♯ を書く代わりに、楽譜の始めにまとめて書いたものが調号。5度上へ進むたびに♯が1つ、5度下へ進むたびに♭が1つ増える",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(f"{out}/ex15-調号ができる手順.png", dpi=120)
plt.close(fig)


def tone(semi, sec, amp=0.55):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (semi / 12)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.06)


gap = np.zeros(int(RATE * 0.7))
parts = []
for tonic in (0, 7, 2, 5):
    t0 = tonic - 12 if tonic >= 7 else tonic  # 高くなりすぎないように、ソ以上は1オクターブ下げる
    mel = np.concatenate([tone(t0 + x, 0.36) for x in MAJ])
    dr = tone(t0 - 12, len(mel) / RATE + 0.4, 0.28)
    dr[:len(mel)] += mel
    parts += [dr, gap]
w = f"{out}/ex16-調号の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
