"""段階2-1(#204): 旋法と調の違いの図と音。

ex30-旋法と調: 調 ＝ 中心の音(主音)の高さ ＋ 長調か短調か(Wikipedia「Key (music)」英語版)。
  長調の音階はイオニア旋法、自然短音階はエオリア旋法と同じ並び(Wikipedia「Minor scale」英語版)。
  ドリアやリディアは、調の名前には使わない(Wikipedia「Key (music)」)
  下段: 短調では、7番目の音を半音上げて導音を作る(和声的短音階)。導音は主音の半音下の音(Wikipedia「Minor scale」「Tonality」)
ex31-導音のあるなし: ラの自然短音階(エオリア)で終わる和音 ミ・ソ・シ → ラ・ド・ミ と、
  和声的短音階で終わる和音 ミ・ソ♯・シ → ラ・ド・ミ。続けて、メロディーだけで ソ→ラ と ソ♯→ラ

使い方: python s2_1_key_vs_mode.py <出力フォルダ>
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


def row(ax, x0, y, names, hi=None, red=None):
    for i, n in enumerate(names):
        fc = "#ffe4b5" if i in (0, len(names) - 1) else "white"
        if red and i in red:
            fc = "#ffdede"
        ax.add_patch(Rectangle((x0 + i * 0.8, y), 0.75, 0.6, facecolor=fc, edgecolor="#333"))
        ax.text(x0 + i * 0.8 + 0.37, y + 0.3, n, ha="center", va="center", fontsize=11, color="#d00000" if red and i in red else "#333")


fig, ax = plt.subplots(figsize=(14, 8.5))
ax.text(0, 9.3, "調 ＝ 中心の音(主音)の高さ ＋ 長調か短調か。長調・短調は、旋法のうち2つの並びにあたる", fontsize=13, weight="bold")
R = [("ハ長調", "ドが中心 ＋ 長調(イオニア旋法と同じ並び)", ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"], None),
     ("ト長調", "ソが中心 ＋ 長調(イオニア旋法と同じ並び)", ["ソ", "ラ", "シ", "ド", "レ", "ミ", "ファ♯", "ソ"], None),
     ("イ短調(自然短音階)", "ラが中心 ＋ 短調(エオリア旋法と同じ並び)", ["ラ", "シ", "ド", "レ", "ミ", "ファ", "ソ", "ラ"], None),
     ("レのドリア旋法", "調の名前にはならない(「ニ・ドリア調」とは言わない)", ["レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド", "レ"], None)]
for i, (nm, desc, ns, red) in enumerate(R):
    y = 7.8 - i * 1.25
    ax.text(0, y + 0.3, nm, fontsize=12, va="center")
    row(ax, 3.2, y, ns, red=red)
    ax.text(9.8, y + 0.3, desc, fontsize=10.5, va="center", color="#555")
ax.text(0, 2.3, "短調では、終わりを強くするため、7番目の音を半音上げることが多い(和声的短音階)", fontsize=12, weight="bold")
ax.text(0, 1.3, "イ短調(和声的短音階)", fontsize=12, va="center")
row(ax, 3.2, 1.0, ["ラ", "シ", "ド", "レ", "ミ", "ファ", "ソ♯", "ラ"], red={6})
ax.text(9.8, 1.3, "ソ♯は主音ラの半音下 ＝ 導音。\n半音上がって主音ラに着く", fontsize=10.5, va="center", color="#d00000")
ax.text(0, 0.1, "エオリア旋法(自然短音階)のソは主音ラの全音下で、導音がない", fontsize=10.5, color="#555")
ax.set_xlim(-0.2, 15)
ax.set_ylim(-0.3, 9.8)
ax.axis("off")
fig.tight_layout()
fig.savefig(f"{out}/ex30-旋法と調.png", dpi=120)

A3 = 220.0
f = lambda s: A3 * 2 ** (s / 12)


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


def chord(semis, sec):
    return sum(tone(f(s), sec) for s in semis) / len(semis)


Am = [0, 3, 7]
Em = [-5, -2, 2]      # ミ ソ シ
E = [-5, -1, 2]       # ミ ソ♯ シ
parts = [chord(Em, 1.0), chord(Am, 1.6), np.zeros(RATE), chord(E, 1.0), chord(Am, 1.6), np.zeros(RATE),
         tone(f(10), 0.8), tone(f(12), 1.4), np.zeros(int(RATE * 0.6)), tone(f(11), 0.8), tone(f(12), 1.4)]
w = f"{out}/ex31-導音のあるなし.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
