"""段階2-1(#204)の座学のやり直し(基礎から)。鍵盤の図で、半音・全音、音階、中心の音、旋法を1段ずつ見せる。

ex09-鍵盤と半音・全音: 1オクターブの鍵盤。隣り合う鍵盤(黒鍵を含む)の間が半音。半音2つが全音。
  白鍵どうしの間には、間に黒鍵があるところ(全音)と、ないところ(ミとファ、シとド。半音)がある
ex10-白鍵の並びの全音と半音: ドから上のドまで、白鍵を1つずつ進んだときの、全・全・半・全・全・全・半
ex11-出発点を変える: 同じ白鍵を、ドから、レから、ミから弾いたときの全音・半音の並び
ex12-ドからとレからの音: 出発点の音を低く鳴らし続け、ドから上のドまで → レから上のレまで

使い方: python s2_1_basics.py <出力フォルダ>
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

WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
BLACK_AFTER = {0, 1, 3, 4, 5}  # ド・レ・ファ・ソ・ラ の右に黒鍵がある


def keyboard(ax, n_white, start=0, x0=0.0, y0=0.0, w=1.0, h=3.0, hi=None, labels=True):
    hi = hi or {}
    for i in range(n_white):
        k = (start + i) % 7
        ax.add_patch(Rectangle((x0 + i * w, y0), w, h, facecolor=hi.get(i, "white"), edgecolor="#333", zorder=1))
        if labels:
            ax.text(x0 + i * w + w / 2, y0 + 0.3, WN[k], ha="center", fontsize=12, zorder=3)
    for i in range(n_white - 1):
        if (start + i) % 7 in BLACK_AFTER:
            ax.add_patch(Rectangle((x0 + (i + 1) * w - w * 0.3, y0 + h * 0.4), w * 0.6, h * 0.6, facecolor="#222", zorder=2))


# ex09
fig, ax = plt.subplots(figsize=(13, 6))
keyboard(ax, 8)
# 半音の例: ド→ド♯(黒鍵)、ミ→ファ
ax.annotate("", xy=(1.0, 3.4), xytext=(0.5, 3.4), arrowprops=dict(arrowstyle="->", color="#d00000", lw=2))
ax.text(0.75, 3.55, "半音", ha="center", color="#d00000", fontsize=11)
ax.text(0.75, 3.95, "ド→すぐ右の黒鍵", ha="center", color="#d00000", fontsize=9)
ax.annotate("", xy=(3.5, 3.4), xytext=(2.5, 3.4), arrowprops=dict(arrowstyle="->", color="#d00000", lw=2))
ax.text(3.0, 3.55, "半音", ha="center", color="#d00000", fontsize=11)
ax.text(3.0, 3.95, "ミ→ファ(間に黒鍵なし)", ha="center", color="#d00000", fontsize=9)
ax.annotate("", xy=(7.5, 3.4), xytext=(6.5, 3.4), arrowprops=dict(arrowstyle="->", color="#d00000", lw=2))
ax.text(7.0, 3.55, "半音", ha="center", color="#d00000", fontsize=11)
ax.text(7.0, 3.95, "シ→ド(間に黒鍵なし)", ha="center", color="#d00000", fontsize=9)
ax.annotate("", xy=(5.5, -0.4), xytext=(4.5, -0.4), arrowprops=dict(arrowstyle="->", color="#1f5fbf", lw=2))
ax.text(5.0, -0.85, "全音 ＝ 半音2つ\nソ→(黒鍵)→ラ", ha="center", color="#1f5fbf", fontsize=10)
ax.set_xlim(-0.3, 8.3)
ax.set_ylim(-1.5, 4.5)
ax.axis("off")
ax.set_title("鍵盤では、隣り合う鍵盤(黒鍵も数える)の間が半音。半音2つで全音。白鍵どうしでも、ミとファ、シとドの間だけは半音", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex09-鍵盤と半音・全音.png", dpi=120)

# ex10
def steps_from(start):
    s = []
    for i in range(7):
        k = (start + i) % 7
        s.append("全" if k in BLACK_AFTER else "半")
    return s


fig, ax = plt.subplots(figsize=(13, 5))
keyboard(ax, 8, hi={0: "#ffe4b5", 7: "#ffe4b5"})
for i, st in enumerate(steps_from(0)):
    col = "#d00000" if st == "半" else "#1f5fbf"
    ax.annotate("", xy=(i + 1.5, 3.4), xytext=(i + 0.5, 3.4), arrowprops=dict(arrowstyle="->", color=col, lw=2))
    ax.text(i + 1.0, 3.6, st, ha="center", fontsize=14, color=col)
ax.text(4.0, -0.7, "白鍵だけをドから上のドまで弾くと、全・全・半・全・全・全・半 の順に進む(これが長音階、ドレミファソラシド)", ha="center", fontsize=11)
ax.set_xlim(-0.3, 8.3)
ax.set_ylim(-1.2, 4.2)
ax.axis("off")
ax.set_title("白鍵の7つの音を、ドから順に弾いたときの、全音と半音の並び", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex10-白鍵の並びの全音と半音.png", dpi=120)

# ex11
fig, ax = plt.subplots(figsize=(14, 9))
for row, start in enumerate([0, 1, 2]):
    y0 = 8 - row * 3.6
    keyboard(ax, 8, start=start, y0=y0 - 2.4, h=2.4, hi={0: "#ffe4b5", 7: "#ffe4b5"})
    for i, st in enumerate(steps_from(start)):
        col = "#d00000" if st == "半" else "#1f5fbf"
        ax.text(i + 1.0, y0 + 0.2, st, ha="center", fontsize=14, color=col)
    ax.text(-0.3, y0 - 1.2, f"{WN[start]}から", ha="right", va="center", fontsize=13)
    seq = "・".join(steps_from(start))
    ax.text(8.4, y0 - 1.2, seq, ha="left", va="center", fontsize=12)
ax.set_xlim(-1.6, 12.5)
ax.set_ylim(-3.2, 8.8)
ax.axis("off")
ax.set_title("同じ白鍵だけを弾いても、どの音から弾き始めるかで、全音と半音の順番が変わる(橙色が出発点＝中心の音)", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex11-出発点を変える.png", dpi=120)

# ex12
C4 = 261.63
WS = [0, 2, 4, 5, 7, 9, 11]
semi = lambda i: WS[i % 7] + 12 * (i // 7)


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


parts = []
for start in (0, 1):
    seq = list(range(start, start + 8))
    mel = np.concatenate([tone(C4 * 2 ** (semi(i) / 12), 0.5) for i in seq + seq[-2::-1]])
    parts += [mel + tone(C4 * 2 ** ((semi(start) - 12) / 12), len(mel) / RATE, 0.6), np.zeros(RATE)]
w = f"{out}/ex12-ドからとレからの音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
