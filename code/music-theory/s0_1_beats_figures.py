"""段階0-1(#190): 純正と平均律の違いを、周波数の図とうなりの図で見る。

ex16 倍音の図: 2つの音の倍音を縦線で並べる。純正なら、近い倍音がぴったり重なる。
     平均律では少しずれ、そのずれ(Hz)が1秒あたりのうなりの回数になる。
ex17 うなりの図: tone.py と同じ合成音の、音量の変化(包絡)を1秒分描く。
     平らなら、うならない。波打てば、うなっている。
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

from tone import HARMONICS, RATE, _note, cents_to_ratio

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
BLUE, ORANGE, RED = "#1f5fbf", "#e07b00", "#d00000"

# ex16: 倍音の図
pairs = [
    ("5度 ド-ソ", 3 / 2, cents_to_ratio(700), (3, 2)),     # ドの3倍音とソの2倍音
    ("長3度 ド-ミ", 5 / 4, cents_to_ratio(400), (5, 4)),   # ドの5倍音とミの4倍音
]
fig, axes = plt.subplots(2, 2, figsize=(11, 5.4), sharey=True)
for row, (name, just, equal, (kl, ku)) in enumerate(pairs):
    for col, (label, r) in enumerate([("純正", just), ("平均律", equal)]):
        ax = axes[row][col]
        lo = [C4 * k for k in HARMONICS]
        hi = [C4 * r * k for k in HARMONICS]
        ax.vlines(lo, 0, 1, color=BLUE, lw=2, label="ドの倍音")
        ax.vlines(hi, 0, 0.8, color=ORANGE, lw=2, label="上の音の倍音")
        a, b = C4 * kl, C4 * r * ku
        ax.annotate(f"ずれ {abs(a - b):.1f}Hz\n→1秒に{abs(a - b):.1f}回うなる" if abs(a - b) > 0.05 else "ぴったり重なる\n→うならない",
                    xy=((a + b) / 2, 1.0), xytext=((a + b) / 2, 1.25), ha="center", fontsize=11,
                    color=RED, arrowprops=dict(arrowstyle="->", color=RED))
        ax.set_title(f"{name}({label})", fontsize=12)
        ax.set_xlim(0, 1700)
        ax.set_ylim(0, 1.6)
        ax.set_yticks([])
        if row == 1:
            ax.set_xlabel("周波数(Hz)")
axes[0][0].legend(loc="upper left", fontsize=9)
fig.suptitle("純正なら近い倍音が重なり、平均律ではわずかにずれる", fontsize=14)
fig.tight_layout()
fig.savefig(f"{out}/ex16-倍音の重なり.png", dpi=200)

# ex17: うなりの図。うなりを起こす「近い倍音の2本」だけを取り出して、足した波形を描く。
# 2本の周波数の差が、1秒あたりのうなりの回数になる。音全体ではこの成分は小さく、図では見えにくいため
JUST = {"C": 1, "D": 9 / 8, "E": 5 / 4, "F": 4 / 3, "G": 3 / 2, "A": 5 / 3}
EQ = {"C": 0, "D": 200, "E": 400, "F": 500, "G": 700, "A": 900}
fj = lambda c: C4 * JUST[c]
fe = lambda c: C4 * cents_to_ratio(EQ[c])
comma = C4 * 1.5 ** 12 / 2 ** 7
# (名前, 純正の2本, 平均律の2本, 何倍音どうしか)
rows = [
    ("5度 ド-ソ", (3 * fj("C"), 2 * fj("G")), (3 * fe("C"), 2 * fe("G")), "ドの3倍音とソの2倍音"),
    ("長3度 ド-ミ", (5 * fj("C"), 4 * fj("E")), (5 * fe("C"), 4 * fe("E")), "ドの5倍音とミの4倍音"),
    ("5度 レ-ラ", (3 * fj("D"), 2 * fj("A")), (3 * fe("D"), 2 * fe("A")), "レの3倍音とラの2倍音"),
]
t = np.arange(int(RATE * 1.0)) / RATE
fig, axes = plt.subplots(len(rows) + 1, 2, figsize=(11, 9.6), sharex=True)
def draw(ax, f1, f2, color, title):
    y = np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t)
    ax.plot(t, y, color=color, lw=0.3)
    ax.set_ylim(-2.2, 2.2)
    ax.set_yticks([])
    d = abs(f1 - f2)
    ax.set_title(f"{title}\n差 {d:.1f}Hz" + ("(うならない)" if d < 0.05 else f"(1秒に{d:.1f}回うなる)"), fontsize=10)
for i, (name, pj, pe, what) in enumerate(rows):
    keyboard = "(ハ長調に合わせた鍵盤)" if name.startswith("5度 レ") else ""
    draw(axes[i][0], *pj, BLUE, f"{name} 純正律{keyboard}: {what}")
    draw(axes[i][1], *pe, ORANGE, f"{name} 平均律: {what}")
draw(axes[-1][0], C4, C4, BLUE, "元のドを2つ")
draw(axes[-1][1], C4, comma, RED, "元のドと、5度を12回積んだド")
for ax in axes[-1]:
    ax.set_xlabel("時間(秒)")
fig.suptitle("うなりを起こす2本の倍音だけを足した波形(1秒分)。帯の太さが変われば、うなっている", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex17-うなりの波形.png", dpi=200)
print("ok")
