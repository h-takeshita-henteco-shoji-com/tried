"""段階3-1(#210)の座学: 拍の強さの段と、シンコペーションの形を、手順の図と音にする。

ex01-拍の強さの段: 2/4拍子の1小節を、拍 → 8分(表と裏)→ 16分 と半分ずつ分け、位置ごとの強さを棒の高さで示す
ex02-シンコペーションの3つの形: 普通の8分音符 → (1)弱い位置を強く → (2)弱い位置の音を次の強い位置までのばす(タイ)
    → (3)強い位置を休む。16分の升目の上に音の長さを横棒で描き、強い位置をまたいだ所を赤で示す
ex03-シンコペーションの3つの形の音: 低い音で拍を刻み続け、ex02 の4段を2小節ずつ、2回くり返して鳴らす
ex04-3+3+2の形: 8つの16分音符を 3+3+2 に分ける。アクセントの位置、長さ、ハバネラ(3+1+2+2)を並べる
ex05-3+3+2の音: 拍を刻み続け、16分を均等に → 3+3+2 のアクセント → 3+3+2 の長さ → ハバネラ
音はすべて12平均律。四分音符 = 80
使い方: python s3_1_lecture.py <出力フォルダ>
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
W = {0: 4, 4: 3, 2: 2, 6: 2}  # 2/4拍子の16分の位置ごとの強さ。奇数の位置は 1
COUNT = ["1", "", "と", "", "2", "", "と", ""]


def weight(p):
    return W.get(p % 8, 1)


def grid(ax, y, label, notes=(), rests=(), accents=(), show_w=False, bars=1):
    """16分の升目を描き、notes=(始まり, 長さ) の音を横棒で描く。強い位置(拍の頭)をまたぐ音は赤。"""
    n = 8 * bars
    for p in range(n):
        ax.add_patch(Rectangle((p, y), 1, 0.5, facecolor="white", edgecolor=GRAY))
        if show_w:
            h = weight(p) * 0.25
            ax.add_patch(Rectangle((p + 0.2, y + 0.6), 0.6, h, facecolor=DARK if p % 4 == 0 else BLUE))
    for b in range(bars + 1):
        ax.plot([8 * b, 8 * b], [y - 0.1, y + 0.6], color="#000", lw=2)
    for b in range(bars):
        ax.plot([8 * b + 4] * 2, [y - 0.05, y + 0.55], color="#666", lw=1, ls="--")
    for s, l in notes:
        cross = any((q % 4 == 0) for q in range(s + 1, s + l))
        ax.add_patch(Rectangle((s + 0.05, y + 0.08), l - 0.1, 0.34, facecolor=RED if cross else DARK))
        if s in accents:
            ax.text(s + 0.5, y + 0.62, ">", ha="center", fontsize=14, color=RED, fontweight="bold")
    for s in rests:
        ax.text(s + 1, y + 0.25, "休", ha="center", va="center", fontsize=10, color="#666")
    ax.text(-0.3, y + 0.25, label, ha="right", va="center", fontsize=11)


# ---- ex01 拍の強さの段 ----
fig, ax = plt.subplots(figsize=(11, 6.2))
rows = [("手順1 拍を刻む(2/4拍子 = 1小節に2拍)", [0, 4], 4),
        ("手順2 1拍を2つに分ける(表と裏)", [0, 2, 4, 6], 2),
        ("手順3 さらに2つに分ける(16分音符)", list(range(8)), 1)]
for i, (lab, ons, ln) in enumerate(rows):
    y = 4.6 - i * 1.5
    ax.text(0, y + 0.85, lab, fontsize=11)
    for p in range(8):
        ax.add_patch(Rectangle((p, y), 1, 0.5, facecolor="white", edgecolor=GRAY))
    for s in ons:
        ax.add_patch(Rectangle((s + 0.05, y + 0.08), ln - 0.1, 0.34, facecolor=DARK if s % 4 == 0 else BLUE))
    for b in (0, 8):
        ax.plot([b, b], [y - 0.1, y + 0.6], color="#000", lw=2)
y = -0.9
ax.text(0, y + 1.95, "手順4 位置ごとの強さ(棒が高いほど強い)", fontsize=11)
for p in range(8):
    ax.add_patch(Rectangle((p + 0.2, y + 0.5), 0.6, weight(p) * 0.3, facecolor=DARK if p % 4 == 0 else BLUE))
    ax.text(p + 0.5, y + 0.2, ["1拍目の頭", "", "8分の裏", "", "2拍目の頭", "", "8分の裏", ""][p] or "16分の裏",
            ha="center", fontsize=8)
ax.text(4, -1.45, "強さの順: 1拍目の頭 > 2拍目の頭 > 8分の裏 > 16分の裏。シンコペーションのない旋律は、強い位置で新しい音を始める",
        ha="center", fontsize=10)
ax.set_xlim(-0.3, 8.3)
ax.set_ylim(-1.7, 5.8)
ax.axis("off")
fig.savefig(f"{out}/ex01-拍の強さの段.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- ex02 シンコペーションの3つの形 ----
PAT = [("比べる元 普通の8分音符", [(0, 2), (2, 2), (4, 2), (6, 2)], [], [0, 4]),
       ("形1 弱い位置(裏)を強く", [(0, 2), (2, 2), (4, 2), (6, 2)], [], [2, 6]),
       ("形2 裏の音を、次の拍の頭まで\nのばす(タイでつなぐ)", [(0, 2), (2, 4), (6, 2)], [], [2]),
       ("形3 拍の頭を休む", [(2, 2), (6, 2)], [0, 4], [2, 6])]
fig, ax = plt.subplots(figsize=(11, 6))
for i, (lab, ns, rs, acc) in enumerate(PAT):
    grid(ax, 4.5 - i * 1.4, lab, ns, rs, acc)
ax.text(4, -0.2, "赤 = 拍の頭をまたいでのびる音。> = 強く弾く。どの形も、強い位置と、音が強く聞こえる位置がずれる", ha="center", fontsize=10)
for p in range(8):
    ax.text(p + 0.5, 5.5, COUNT[p], ha="center", fontsize=10, color="#666")
ax.set_xlim(-4.2, 8.3)
ax.set_ylim(-0.5, 5.9)
ax.axis("off")
fig.savefig(f"{out}/ex02-シンコペーションの3つの形.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- ex04 3+3+2 ----
PAT2 = [("手順1 16分音符を均等に", [(p, 1) for p in range(8)], [0, 4]),
        ("手順2 3+3+2 に分けて、\n頭を強く", [(p, 1) for p in range(8)], [0, 3, 6]),
        ("手順3 3+3+2 の長さで弾く", [(0, 3), (3, 3), (6, 2)], [0, 3, 6]),
        ("参考 ハバネラ(3+1+2+2)", [(0, 3), (3, 1), (4, 2), (6, 2)], [0, 3])]
fig, ax = plt.subplots(figsize=(11, 6))
for i, (lab, ns, acc) in enumerate(PAT2):
    grid(ax, 4.5 - i * 1.4, lab, ns, [], acc)
for p in range(8):
    ax.text(p + 0.5, 5.5, COUNT[p], ha="center", fontsize=10, color="#666")
ax.text(4, -0.2, "3+3+2 の2つ目の音は、2拍目の頭(強い位置)の1つ前の、16分の裏で始まる。手順3 では、この音が2拍目の頭をまたぐ(赤)",
        ha="center", fontsize=10)
ax.set_xlim(-4.2, 8.3)
ax.set_ylim(-0.5, 5.9)
ax.axis("off")
fig.savefig(f"{out}/ex04-3+3+2の形.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- 音 ----
Q = 60 / 80
S = Q / 4  # 16分音符1つの秒数


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 3.0) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


def render(events, total):
    """events = [(始まりの秒, 周波数, 長さの秒, 大きさ)]"""
    y = np.zeros(int(RATE * (total + 1)))
    for st, f, d, a in events:
        x = pluck(f, d, a)
        i = int(RATE * st)
        y[i:i + len(x)] += x
    return y


def hz(semi):
    return 261.63 * 2 ** (semi / 12)


def beats(bars, t0):
    """拍を刻む低い音(1拍目は少し強く)"""
    return [(t0 + (b * 8 + p) * S, hz(-24), S * 1.5, 0.35 if p == 0 else 0.25) for b in range(bars) for p in (0, 4)]


def melody(pat, acc, rests, bars, t0, note=7):
    ev = []
    for b in range(bars):
        for s, l in pat:
            a = 0.75 if s in acc else 0.38
            ev.append((t0 + (b * 8 + s) * S, hz(note), l * S * 0.95, a))
    return ev


ev, t = [], 0.0
for _, ns, rs, acc in PAT:
    for rep in range(2):
        ev += beats(2, t) + melody(ns, acc, rs, 2, t)
        t += 16 * S
    t += Q
w = f"{out}/ex03-シンコペーションの3つの形の音.wav"
_save(w, render(ev, t), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

ev, t = [], 0.0
for _, ns, acc in PAT2:
    for rep in range(2):
        ev += beats(2, t) + melody(ns, acc, [], 2, t, note=12)
        t += 16 * S
    t += Q
w = f"{out}/ex05-3+3+2の音.wav"
_save(w, render(ev, t), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
