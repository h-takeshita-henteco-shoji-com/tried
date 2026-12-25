"""段階3-1(#210)の座学: ラグタイムの左手と右手を、手順を分けて図と音にする。曲の形と年表も図にする。

ex06-ラグタイムの両手: 2/4拍子の1小節を16分の升目で描く。左手(低音と和音を8分で交互に)と、
    右手を 均等な16分 → 3+3+2 のアクセント → 16分・8分・16分(拍ごと)→ 次の小節の頭を先取り、の順に変える
ex07-ラグタイムの両手の音: 左手だけ → 右手を均等な16分で重ねる → 3+3+2 → 16分・8分・16分 → 先取り。各4小節
    和音は ハ長調の C C G7 C。旋律は和音の音(ソ ド ミ …)を順に使う。Claude が作った練習用の形で、曲の引用ではない
ex08-メイプル・リーフ・ラグの形: A A B B A C C D D の箱。A と B は変イ長調。トリオは C と D で、C は変ニ長調、D は変イ長調に戻る。各16小節
ex09-ラグタイムの年表: 1890年代から1970年代まで
音はすべて12平均律。四分音符 = 80
使い方: python s3_1_rag.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, DARK, RED, GRAY, GREEN = "#9ecbff", "#4a7fd6", "#d00000", "#cccccc", "#7fbf7f"
COUNT = ["1", "", "と", "", "2", "", "と", ""]

LEFT = [(0, 2, "低音"), (2, 2, "和音"), (4, 2, "低音"), (6, 2, "和音")]
RIGHT = [("手順2 右手: 16分音符を均等に", [(p, 1) for p in range(8)], [0, 4]),
         ("手順3 右手: 3+3+2 に分けて頭を強く", [(p, 1) for p in range(8)], [0, 3, 6]),
         ("手順4 右手: 拍ごとに 16分・8分・16分", [(0, 1), (1, 2), (3, 1), (4, 1), (5, 2), (7, 1)], [1, 5]),
         ("手順5 右手: 最後の音を、次の小節の\n頭までのばす(先取り)", [(0, 1), (1, 2), (3, 1), (4, 1), (5, 2), (7, 2)], [1, 5, 7])]


def row(ax, y, label, notes, acc, color=DARK, width=10):
    for p in range(width):
        ax.add_patch(Rectangle((p, y), 1, 0.5, facecolor="white" if p < 8 else "#f4f4f4", edgecolor=GRAY))
    for b in (0, 8):
        ax.plot([b, b], [y - 0.1, y + 0.6], color="#000", lw=2)
    ax.plot([4, 4], [y - 0.05, y + 0.55], color="#666", lw=1, ls="--")
    for s, l, *txt in notes:
        cross = any(q % 4 == 0 for q in range(s + 1, s + l))
        ax.add_patch(Rectangle((s + 0.05, y + 0.08), l - 0.1, 0.34, facecolor=RED if cross else color))
        if txt:
            ax.text(s + l / 2, y + 0.25, txt[0], ha="center", va="center", fontsize=9, color="white")
        if s in acc:
            ax.text(s + 0.5, y + 0.62, ">", ha="center", fontsize=14, color=RED, fontweight="bold")
    ax.text(-0.3, y + 0.25, label, ha="right", va="center", fontsize=10.5)


# ---- ex06 ----
fig, ax = plt.subplots(figsize=(12, 7.5))
row(ax, 6.0, "手順1 左手: 低音と和音を交互に", LEFT, [], color="#6b6b6b")
for i, (lab, ns, acc) in enumerate(RIGHT):
    row(ax, 4.6 - i * 1.4, lab, ns, acc)
for p in range(8):
    ax.text(p + 0.5, 6.95, COUNT[p], ha="center", fontsize=10, color="#666")
ax.text(9, 6.95, "次の小節", ha="center", fontsize=9, color="#666")
ax.text(4.5, -0.3, "左手は拍の頭と裏を同じ間隔で刻み続ける。右手だけが、強い位置からずれた所で音を始め、強い位置をまたいでのばす(赤)",
        ha="center", fontsize=10)
ax.set_xlim(-5.0, 10.3)
ax.set_ylim(-0.6, 7.3)
ax.axis("off")
fig.savefig(f"{out}/ex06-ラグタイムの両手.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- ex08 曲の形 ----
fig, ax = plt.subplots(figsize=(12, 3.2))
COL = {"A": "#cfe3ff", "B": "#ffe0b3", "C": "#d5f0d5", "D": "#f3d6f3"}
KEY = {"A": "変イ長調", "B": "変イ長調", "C": "変ニ長調", "D": "変イ長調"}
for i, s in enumerate("AABBACCDD"):
    ax.add_patch(FancyBboxPatch((i * 1.3, 0), 1.15, 1.4, boxstyle="round,pad=0.02", facecolor=COL[s], edgecolor="#555"))
    ax.text(i * 1.3 + 0.575, 1.0, s, ha="center", fontsize=16, fontweight="bold")
    ax.text(i * 1.3 + 0.575, 0.4, KEY[s], ha="center", va="center", fontsize=8.5)
ax.text(0, 1.75, "メイプル・リーフ・ラグ(1899年): 2/4拍子、Tempo di marcia(行進曲の速さで)。どの部分も16小節", fontsize=11)
ax.plot([5 * 1.3, 9 * 1.3 - 0.15], [-0.12, -0.12], color="#555", lw=1.5)
ax.text(7 * 1.3, -0.4, "トリオ(C と D)", ha="center", fontsize=9.5)
ax.text(0, -0.85, "A を1回はさんでから、トリオの C と D へ進む。C で主調の4度上の調(下属調、変ニ長調)へ移り、D で変イ長調に戻る",
        fontsize=10)
ax.set_xlim(-0.2, 11.8)
ax.set_ylim(-1.1, 2.1)
ax.axis("off")
fig.savefig(f"{out}/ex08-メイプル・リーフ・ラグの形.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- ex09 年表 ----
EV = [(1890, "1890年代  ケークウォーク(踊りと、その音楽)が流行。バンジョーとフィドルの合奏では、バンジョーがシンコペーションを受け持つ", 0),
      (1897, "1897年  トム・ターピン「ハーレム・ラグ」、ウィリアム・クレル「ミシシッピ・ラグ」", 0),
      (1899, "1899年  ジョプリン「メイプル・リーフ・ラグ」。1部につき1セントの印税。最初の400部が売れるのに1年", 1),
      (1905, "1905年  楽譜に「速く弾いてはいけない。ラグタイムを速く弾くのは、いつでも正しくない」と書く", 0),
      (1908, "1908年  ジョプリンが教本「ラグタイムの学校」を自分で出版", 1),
      (1921, "1920年代初め  ジャズが、ラグタイムより広く聴かれるようになる", 1),
      (1971, "1970年代  リフキンの録音(1971年のグラミー賞候補)、映画「スティング」(1973年)で再び広まる", 0)]
fig, ax = plt.subplots(figsize=(12, 5.5))
ax.plot([1885, 1980], [0, 0], color="#333", lw=2)
for k, (yr, txt, side) in enumerate(EV):
    yy = 4.0 - k * 0.55
    x = 1885 + (yr - 1885) * 0.9 if yr < 1930 else 1885 + 45 * 0.9 + (yr - 1930) * 0.5
    ax.plot([x, x], [0, yy], color=GRAY, lw=1)
    ax.plot([x], [0], "o", color=DARK)
    ax.text(x + 0.6, yy, txt, va="center", fontsize=9.5)
ax.text(1885, -0.45, "1930年より右は、目盛りを縮めて描いた", fontsize=8.5, color="#666")
ax.set_xlim(1883, 2000)
ax.set_ylim(-0.7, 5.0)
ax.axis("off")
fig.savefig(f"{out}/ex09-ラグタイムの年表.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- ex07 音 ----
Q = 60 / 80
S = Q / 4


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 3.0) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


def hz(semi):
    return 261.63 * 2 ** (semi / 12)


CH = [("C", -24, [-8, -5, 0], [7, 12, 16, 19]),
      ("C", -24, [-8, -5, 0], [7, 12, 16, 19]),
      ("G7", -29, [-7, -1, 2], [7, 11, 14, 17]),
      ("C", -24, [-8, -5, 0], [7, 12, 16, 19])]


def left(t0):
    ev = []
    for b, (_, bass, chord, _) in enumerate(CH):
        for s, l, kind in LEFT:
            st = t0 + (b * 8 + s) * S
            if kind == "低音":
                ev.append((st, hz(bass if s == 0 else bass + 7), l * S * 0.9, 0.42))
            else:
                ev += [(st, hz(c), l * S * 0.8, 0.2) for c in chord]
    return ev


def right(t0, ns, acc):
    ev = []
    tie = any(s + l > 8 for s, l in ns)
    for b, (_, _, _, mel) in enumerate(CH):
        for k, (s, l) in enumerate(ns):
            if tie and b > 0 and s == 0:
                continue  # 前の小節から先取りした音が、ここまでのびている
            if b == len(CH) - 1 and s + l > 8:
                l = 8 - s
            ev.append((t0 + (b * 8 + s) * S, hz(mel[k % 4]), l * S * 0.95, 0.6 if s in acc else 0.32))
    return ev


steps = [None] + RIGHT
ev, t = [], 0.0
for st in steps:
    ev += left(t)
    if st:
        ev += right(t, st[1], st[2])
    t += 32 * S + Q
y = np.zeros(int(RATE * (t + 1)))
for st_, f, d, a in ev:
    x = pluck(f, d, a)
    i = int(RATE * st_)
    y[i:i + len(x)] += x
w = f"{out}/ex07-ラグタイムの両手の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
