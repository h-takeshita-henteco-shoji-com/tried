"""段階3-1(#210)の座学の補い: 8つの16分音符の分け方を並べ、どこで拍の頭をまたぐかを比べる。

ex15-8の分け方: 2+2+2+2(均等)、3+3+2(トレシージョ)、3+1+2+2(ハバネラ)、2+1+2+1+2(シンキージョ)、
    3+2+3、2+3+3(3+3+2 の始まりをずらしたもの)、1+3+3+1 を、2/4拍子の16分の升目に描く。拍の頭をまたぐ音は赤
ex16-8の分け方の音: 低い音で拍を刻み続け、ex15 の7つを、2小節ずつ2回鳴らす。12平均律、四分音符 = 80
使い方: python s3_1_groupings.py <出力フォルダ>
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
G = [("2+2+2+2", "均等(シンコペーションなし)"), ("3+3+2", "トレシージョ"), ("3+1+2+2", "ハバネラ"),
     ("2+1+2+1+2", "シンキージョ"), ("3+2+3", "3+3+2 を2つ目から始めたもの"), ("2+3+3", "3+3+2 を3つ目から始めたもの"),
     ("1+3+3+1", "")]


def notes(g):
    st, ns = 0, []
    for l in map(int, g.split("+")):
        ns.append((st, l))
        st += l
    return ns


fig, ax = plt.subplots(figsize=(11, 8))
for i, (g, name) in enumerate(G):
    y = 6.3 - i * 1.0
    for p in range(8):
        ax.add_patch(Rectangle((p, y), 1, 0.5, facecolor="white", edgecolor="#cccccc"))
    for b in (0, 8):
        ax.plot([b, b], [y - 0.1, y + 0.6], color="#000", lw=2)
    ax.plot([4, 4], [y - 0.05, y + 0.55], color="#666", lw=1, ls="--")
    n_cross = 0
    for s, l in notes(g):
        cross = any(q % 4 == 0 for q in range(s + 1, s + l))
        n_cross += cross
        ax.add_patch(Rectangle((s + 0.05, y + 0.08), l - 0.1, 0.34, facecolor="#d00000" if cross else "#4a7fd6"))
    ax.text(-0.3, y + 0.25, g + ("  " + name if name else ""), ha="right", va="center", fontsize=10.5)
    ax.text(8.3, y + 0.25, f"拍の頭をまたぐ音: {n_cross}", va="center", fontsize=9.5)
for p, c in enumerate(["1", "", "と", "", "2", "", "と", ""]):
    ax.text(p + 0.5, 7.0, c, ha="center", fontsize=10, color="#666")
ax.text(4, -0.4, "どれも8つの16分音符の分け方。赤 = 2拍目の頭をまたいでのびる音。数字の並びで、音の始まる位置が決まる", ha="center", fontsize=10)
ax.set_xlim(-6.5, 11.5)
ax.set_ylim(-0.7, 7.3)
ax.axis("off")
fig.savefig(f"{out}/ex15-8の分け方.png", dpi=150, bbox_inches="tight")
plt.close(fig)

S = 60 / 80 / 4


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 3.0) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


ev, t = [], 0.0
for g, _ in G:
    for bar in range(4):
        t0 = t + bar * 8 * S
        ev += [(t0 + p * S, 65.41, S * 1.5, 0.4 if p == 0 else 0.25) for p in (0, 4)]
        ev += [(t0 + s * S, 523.25, l * S * 0.95, 0.5) for s, l in notes(g)]
    t += 32 * S + 0.8
y = np.zeros(int(RATE * (t + 1)))
for st, f, d, a in ev:
    x = pluck(f, d, a)
    i = int(RATE * st)
    y[i:i + len(x)] += x
w = f"{out}/ex16-8の分け方の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
