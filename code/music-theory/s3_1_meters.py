"""段階3-1(#210)の座学の補い: シンコペーションは2/4拍子だけのものではないことを、3/4と4/4で示す。

ex10-拍子ごとのシンコペーション: 4/4、3/4、2/4 の1小節を8分の升目で描く。上の段は位置ごとの強さ、下の段は
    「裏の音を、次の強い位置までのばす」形(形2)。同じ形でも、どこが強い位置かは拍子が決める
ex11-拍子ごとのシンコペーションの音: 低い音で拍を刻み(小節の頭は強く)、4/4、3/4、2/4 の順に、普通の8分音符 2小節 → 形2 2小節
音はすべて12平均律。四分音符 = 80
使い方: python s3_1_meters.py <出力フォルダ>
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
BLUE, DARK, RED, GRAY = "#9ecbff", "#4a7fd6", "#d00000", "#cccccc"

# 8分の位置ごとの強さ(4 = 小節の頭、3 = 中くらいの拍、2 = 弱い拍、1 = 8分の裏)
M = {"4/4拍子": [4, 1, 2, 1, 3, 1, 2, 1], "3/4拍子": [4, 1, 2, 1, 2, 1], "2/4拍子": [4, 1, 3, 1]}
# 形2: 裏で始めた音を、次の拍の頭(できれば強い位置)をまたいでのばす。(始まり, 長さ) は8分いくつ分か
SYN = {"4/4拍子": [(0, 2), (2, 1), (3, 3), (6, 2)],   # 2拍目の裏から、3拍目(中くらいに強い)をまたぐ
       "3/4拍子": [(0, 1), (1, 2), (3, 3)],           # 1拍目の裏から、2拍目をまたぐ。2拍目の裏から3拍目もまたぐ
       "2/4拍子": [(0, 1), (1, 2), (3, 1)]}           # 1拍目の裏から、2拍目の頭をまたぐ
PLAIN = {k: [(p, 1) for p in range(len(v))] for k, v in M.items()}

fig, axes = plt.subplots(3, 1, figsize=(11, 7.5))
for ax, (name, w) in zip(axes, M.items()):
    n = len(w)
    for p in range(n):
        ax.add_patch(Rectangle((p + 0.2, 1.0), 0.6, w[p] * 0.22, facecolor=DARK if w[p] >= 2 else BLUE))
        ax.text(p + 0.5, 0.82, f"{p // 2 + 1}" if p % 2 == 0 else "と", ha="center", fontsize=9, color="#666")
        ax.add_patch(Rectangle((p, 0), 1, 0.6, facecolor="white", edgecolor=GRAY))
    for b in (0, n):
        ax.plot([b, b], [-0.1, 0.7], color="#000", lw=2)
    for s, l in SYN[name]:
        cross = any(q % 2 == 0 for q in range(s + 1, s + l))
        ax.add_patch(Rectangle((s + 0.05, 0.1), l - 0.1, 0.4, facecolor=RED if cross else DARK))
    ax.text(-0.3, 0.9, name, ha="right", va="center", fontsize=12)
    ax.set_xlim(-2.2, 8.3)
    ax.set_ylim(-0.3, 2.1)
    ax.axis("off")
axes[0].text(0, 2.05, "上 = 位置ごとの強さ(棒が高いほど強い)。下 = 裏で始めた音を、次の拍の頭をまたいでのばす形(赤がまたぐ音)", fontsize=10)
fig.savefig(f"{out}/ex10-拍子ごとのシンコペーション.png", dpi=150, bbox_inches="tight")
plt.close(fig)

E = 60 / 80 / 2  # 8分1つの秒数


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 3.0) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


ev, t = [], 0.0
for name, w in M.items():
    n = len(w)
    for pat in (PLAIN[name], SYN[name]):
        for bar in range(2):
            t0 = t + bar * n * E
            ev += [(t0 + p * E, 65.41, E * 1.5, 0.4 if p == 0 else 0.22) for p in range(0, n, 2)]
            ev += [(t0 + s * E, 392.0, l * E * 0.95, 0.45) for s, l in pat]
        t += 2 * n * E
    t += 1.0
y = np.zeros(int(RATE * (t + 1)))
for st, f, d, a in ev:
    x = pluck(f, d, a)
    i = int(RATE * st)
    y[i:i + len(x)] += x
w = f"{out}/ex11-拍子ごとのシンコペーションの音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
