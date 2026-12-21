"""段階2-1(#204): 7つの旋法を、同じ中心の音(ド)から弾いて比べる図と音。

ex01 は白鍵だけで、中心の音が旋法ごとに違った。ここでは中心の音をドにそろえ、
長音階(イオニア)と比べてどの音が半音下がるか(リディアは上がるか)を示す。
下がる音の数で並べると、リディア(+1) → イオニア(0) → ミクソリディア(1) → ドリア(2) → エオリア(3) → フリギア(4) → ロクリア(5)。
(並べ方は、音の数を数えた結果。明るい・暗いの感じ方との対応は推論)

ex03-ドから弾く7つの旋法: 7段の図。下がる音を青、上がる音を赤で示す
ex04-ドから弾く7つの旋法の音: 低いドを鳴らし続けたまま、上の順に各旋法を上がって下がる

使い方: python s2_1_same_tonic.py <出力フォルダ>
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

MAJOR = [0, 2, 4, 5, 7, 9, 11]
NAMES = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
STEPS = {"リディア": "WWWHWWH", "イオニア": "WWHWWWH", "ミクソリディア": "WWHWWHW", "ドリア": "WHWWWHW",
         "エオリア": "WHWWHWW", "フリギア": "HWWWHWW", "ロクリア": "HWWHWWW"}


def semis(steps):
    s = [0]
    for c in steps[:-1]:
        s.append(s[-1] + (2 if c == "W" else 1))
    return s


fig, ax = plt.subplots(figsize=(14, 8))
for row, (mode, st) in enumerate(STEPS.items()):
    y = 6 - row
    ss = semis(st)
    n_down = sum(1 for a, b in zip(ss, MAJOR) if a < b)
    n_up = sum(1 for a, b in zip(ss, MAJOR) if a > b)
    for k in range(8):
        x = k * 1.0
        if k == 7:
            label, col, fc = "ド", "#333", "#ffe4b5"
        else:
            d = ss[k] - MAJOR[k]
            label = NAMES[k] + ("♭" if d < 0 else "♯" if d > 0 else "")
            col = "#1f5fbf" if d < 0 else "#d00000" if d > 0 else "#333"
            fc = "#ffe4b5" if k == 0 else ("#dbe8ff" if d < 0 else "#ffdede" if d > 0 else "white")
        ax.add_patch(Rectangle((x, y - 0.35), 0.9, 0.7, facecolor=fc, edgecolor="#333"))
        ax.text(x + 0.45, y, label, ha="center", va="center", fontsize=12, color=col)
    tag = f"上がる音 {n_up}" if n_up else f"下がる音 {n_down}"
    ax.text(-0.2, y, f"{mode}\n({tag})", ha="right", va="center", fontsize=11)
ax.annotate("", xy=(8.5, -0.2), xytext=(8.5, 6.3), arrowprops=dict(arrowstyle="->", color="#555"))
ax.text(8.65, 6.2, "明るい", fontsize=10, color="#555", va="center")
ax.text(8.65, -0.1, "暗い", fontsize=10, color="#555", va="center")
ax.text(8.65, 3.0, "(推論)", fontsize=9, color="#555", va="center")
ax.set_xlim(-2.8, 9.6)
ax.set_ylim(-0.7, 7.0)
ax.axis("off")
ax.set_title("中心の音をドにそろえた7つの旋法。長音階(イオニア)より半音下がる音を青(♭)、上がる音を赤(♯)で示す", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex03-ドから弾く7つの旋法.png", dpi=120)

C4 = 261.63
f = lambda s: C4 * 2 ** (s / 12)


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


parts = []
for mode, st in STEPS.items():
    ss = semis(st) + [12]
    seq = ss + ss[-2::-1]
    mel = np.concatenate([tone(f(s), 0.45) for s in seq])
    parts += [mel + tone(f(-12), len(mel) / RATE, 0.6), np.zeros(RATE)]
wav = f"{out}/ex04-ドから弾く7つの旋法の音.wav"
_save(wav, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print("ok")
