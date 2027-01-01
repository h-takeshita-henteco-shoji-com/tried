"""段階3-8(#217): ポリメーターの総当たり。2、3、4、5、7拍子から2つ以上を選ぶ26通りを重ねる。1拍の長さは、どの拍子も同じ。

ex18-ポリメーターの総当たり-1-2つの組: 10通り。頭の位置と、頭がそろうまでの拍数
ex18-ポリメーターの総当たり-2-全部: 26通りの、頭がそろうまでの拍数(帯の長さ)
ex19-ポリメーターの総当たりの音/NN-a拍とb拍….mp3: 1拍0.25秒。頭がそろうまでを1回分、短い組は24拍を超えるまでくり返す(wav は残さない)
ex20-頭だけを取り出す: 3拍子と4拍子のポリメーターの頭だけを取り出すと、4対3のポリリズムになる
ex21-頭だけを取り出す音: 拍と頭(24拍) → 頭だけ(24拍) → 頭だけを4倍速く(4回分)
音: 小さい音 = 共通の拍。澄んだ鐘の和音(CHIME) = 全部の頭がそろった目印(ユーザーの求めで足した)。頭の音は、数ではなく順番で決める。小さい拍子 = 高い太鼓、次 = 低い太鼓、3つ目 = 鉄のベル、4つ目 = 木の棒、5つ目 = 中くらいの太鼓。組を替えても、音色が変わらないようにするため(ユーザーの求め)
使い方: python s3_8_all.py <出力フォルダ>
"""
import os
import sys
from itertools import combinations
from math import lcm

import numpy as np
from matplotlib.patches import Rectangle

from drums import Track
from ewe import BELL, CLAVE, LOW2, _drum
from s3_8_all_sounds import CHIME
from stage3_overview import DARK, RED, plt
from tone import RATE

out = sys.argv[1] if len(sys.argv) > 1 else "out"
NUM = (2, 3, 4, 5, 7)
COL = {2: "#555555", 3: DARK, 4: "#2f8f4e", 5: "#e08a00", 7: "#7a4fb0"}
LOW, HIGH = _drum(95, 12, 0.12), _drum(480, 22, 0.25)
RANK = [(HIGH, 0.5), (LOW, 1.0), (BELL, 0.34), (CLAVE, 0.34), (LOW2, 0.7)]  # 小さい拍子から順に割り当てる。2つの組では、いつも高い太鼓と低い太鼓
ALL = [c for k in range(2, 6) for c in combinations(NUM, k)]
name = lambda c: "と".join(map(str, c))
_t = np.arange(int(RATE * 0.04)) / RATE
CLICK = np.sin(2 * np.pi * 1600 * _t) * np.exp(-_t * 110)

heads = {c: frozenset(b for b in range(lcm(*c)) if any(b % n == 0 for n in c)) for c in ALL}
full = {c: tuple(b for b in range(420) if any(b % n == 0 for n in c)) for c in ALL}
for c in ALL:
    L = lcm(*c)
    print(f"{name(c):<12} そろうまで{L:>4}拍 {L * 0.25:>6.1f}秒 小節 {[L // n for n in c]} 頭が鳴る拍 {len(heads[c])}/{L} = {len(heads[c]) / L:.0%}")
print("頭の位置の違う形", len(set(full.values())), "/ 2と4を両方含む", sum(2 in c and 4 in c for c in ALL))

# ---- ex18-1 ----
fig, ax = plt.subplots(figsize=(15.5, 9.6))
U, y = 0.3, 0.0
for c in [c for c in ALL if len(c) == 2]:
    L = lcm(*c)
    gray = c == (2, 4)
    for n in c:
        y -= 0.42
        ax.plot([0, 35 * U], [y + 0.17] * 2, color="#e5e5e5", lw=1, zorder=0)
        for b in range(0, 36):
            h = b % n == 0
            ax.add_patch(Rectangle((b * U, y + (0 if h else 0.12)), 0.13 if h else 0.05, 0.34 if h else 0.1, facecolor=COL[n] if h else "#bbbbbb"))
        ax.text(-0.15, y + 0.17, str(n), ha="right", va="center", fontsize=11, color=COL[n])
    for b in range(0, 36, L):
        ax.plot([b * U - 0.06] * 2, [y - 0.06, y + 0.86], color=RED, lw=2.4, zorder=3)
    ax.text(-0.6, y + 0.4, f"{c[0]}拍と{c[1]}拍", ha="right", va="center", fontsize=14, fontweight="bold", color="#999" if gray else "#111")
    ax.text(11.5, y + 0.4, f"{L}拍", ha="center", va="center", fontsize=14)
    ax.text(13.1, y + 0.4, f"{L // c[0]}小節と{L // c[1]}小節", ha="center", va="center", fontsize=13, color="#444")
    y -= 0.22
    ax.plot([-2.6, 14.3], [y + 0.07] * 2, color="#cccccc", lw=0.7)
ax.text(0, 0.35, "色の付いた縦の印 = 小節の頭　　赤い線 = 両方の頭がそろう所", fontsize=12.5)
ax.text(11.5, 0.35, "そろうまで", ha="center", fontsize=12.5), ax.text(13.1, 0.35, "その間の小節", ha="center", fontsize=12.5)
ax.text(0, y - 0.35, "2拍と4拍(灰色)では、4拍子の頭は、いつも2拍子の頭と一緒に鳴る。頭はずれない", fontsize=12.5)
ax.set_xlim(-2.8, 14.5), ax.set_ylim(y - 0.6, 0.8), ax.axis("off")
fig.savefig(f"{out}/ex18-ポリメーターの総当たり-1-2つの組.png", dpi=120, bbox_inches="tight")
plt.close(fig)

# ---- ex18-2 ----
fig, ax = plt.subplots(figsize=(15, 11.5))
for k, c in enumerate(sorted(ALL, key=lambda c: (lcm(*c), len(c), c))):
    L, y = lcm(*c), -k * 0.42
    ax.add_patch(Rectangle((0, y), L / 420 * 10, 0.3, facecolor=DARK if not (2 in c and 4 in c) else "#bbbbbb"))
    ax.text(-0.15, y + 0.15, "・".join(map(str, c)), ha="right", va="center", fontsize=13, fontweight="bold", color="#111" if not (2 in c and 4 in c) else "#888")
    ax.text(L / 420 * 10 + 0.12, y + 0.15, f"{L}拍　{L / 4:.0f}秒" if L % 4 == 0 else f"{L}拍　{L / 4:.1f}秒", va="center", fontsize=12.5)
ax.text(0, 0.65, "全部の頭がそろうまでの長さ(1分に240拍で鳴らしたときの秒数)", fontsize=14, fontweight="bold")
ax.text(4.2, -2.3, "灰色は、2と4を両方含む8通り。\n4拍子の頭は、すべて2拍子の頭と重なるので、\n4拍子を抜いても、頭の鳴る位置は変わらない", fontsize=13, linespacing=1.6)
ax.set_xlim(-2.0, 12.0), ax.set_ylim(-25 * 0.42 - 0.2, 1.1), ax.axis("off")
fig.savefig(f"{out}/ex18-ポリメーターの総当たり-2-全部.png", dpi=115, bbox_inches="tight")
plt.close(fig)

# ---- ex19 ----
d = f"{out}/ex19-ポリメーターの総当たりの音"
os.makedirs(d, exist_ok=True)
for k, c in enumerate(ALL):
    L = lcm(*c)
    n = L * max(1, -(-24 // L))
    t = Track(240)
    for b in range(n + 1):
        t.add(CLICK, b, 0.16)
        for m, (x, g) in zip(c, RANK):
            if b % m == 0:
                t.add(x, b, g * 0.85)
        if b % L == 0:
            t.add(CHIME, b, 0.5)
    f = f"{d}/{k + 1:02d}-{name(c)}.wav"
    t.save(f)
    os.remove(f)

# ---- ex20 ----
fig, ax = plt.subplots(figsize=(14, 8.2))
for y0, t, beat in ((4.9, "3拍子と4拍子のポリメーター　共通の拍と、小節の頭", True), (1.9, "頭だけを取り出す　12拍の中に、4つと3つ = 4対3のポリリズム", False)):
    ax.text(0, y0 + 2.15, t, fontsize=14.5, fontweight="bold")
    for n, dy, c, lab in ((3, 1.1, DARK, "3拍子の頭"), (4, 0.1, "#2f8f4e", "4拍子の頭")):
        for b in range(12):
            h = b % n == 0
            if h or beat:
                ax.add_patch(Rectangle((b + 0.03, y0 + dy), 0.94, 0.72, facecolor=c if h else "#eeeeee"))
                ax.text(b + 0.5, y0 + dy + 0.36, str(b // n + 1) if h and not beat else str(b % n + 1), ha="center", va="center", fontsize=15, color="white" if h else "#777", fontweight="bold" if h else None)
            if not beat and h:
                ax.add_patch(Rectangle((b + 0.97, y0 + dy), n - 1, 0.72, facecolor=c, alpha=0.22))
        ax.text(-0.25, y0 + dy + 0.36, lab + (f"\n{12 // n}つに分ける" if not beat else ""), ha="right", va="center", fontsize=13, linespacing=1.4)
ax.text(0, 1.1, "3拍子の頭は、12拍の中に4回。4拍子の頭は、3回。数が入れ替わる", fontsize=14)
ax.text(0, 0.45, "拍子の頭だけを聴くと、頭どうしは、ポリリズムになっている", fontsize=14)
ax.set_xlim(-2.6, 12.2), ax.set_ylim(0.1, 7.5), ax.axis("off")
fig.savefig(f"{out}/ex20-頭だけを取り出す.png", dpi=125, bbox_inches="tight")

t, at, mk = Track(60), 0.0, []
for n, u, click in ((24, 0.3, True), (24, 0.3, False), (48, 0.075, False)):
    mk.append(round(at, 1))
    for b in range(n + 1):
        if click:
            t.add(CLICK, at + b * u, 0.22)
        for m, (x, g) in zip((3, 4), RANK):
            if b % m == 0:
                t.add(x, at + b * u, g * 0.85)
        if b % 12 == 0:
            t.add(CHIME, at + b * u, 0.5)
    at += n * u + 1.0
print("ex21", mk)
t.save(f"{out}/ex21-頭だけを取り出す音.wav")
