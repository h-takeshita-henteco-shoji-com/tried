"""段階3-1(#210)の座学の補い: 8つの16分音符の分け方を、すべて(128通り)並べて図と音にする。

8つの16分音符の間には、区切れる所が7つある。それぞれ「区切る/区切らない」の2通りなので、分け方は 2^7 = 128 通り。
音の数(区切りの数 + 1)ごとに、7個から k-1 個を選ぶ組み合わせの数だけある(1, 7, 21, 35, 35, 21, 7, 1)。
ずれの点数(Claude が決めた目安): 各音について、音がのびている間に通る位置のうち最も強い位置の強さから、
    音の始まる位置の強さを引く(引いて0以下なら0)。全部の音の合計。位置の強さは 1拍目の頭 4、2拍目の頭 3、8分の裏 2、16分の裏 1。
    たとえば 3+3+2 は、2つ目の音(16分の裏、強さ1)が2拍目の頭(強さ3)を通るので 2、3つ目の音(8分の裏、強さ2)は通る位置がないので 0。
    1つ目の音は 8分の裏(強さ2)を通るが、始まりが1拍目の頭(4)なので 0。合計 2
ex17-8の分け方128通り: 音の数ごとに、点数の小さい順に並べた。各升目の上に、番号と、音 ex18 で鳴る秒を書く。弱い位置で始まり拍の頭をまたぐ音は赤
ex18-8の分け方128通りの音: 番号の順に、各分け方を2小節ずつ鳴らす。低い音で拍を刻み続ける。12平均律、四分音符 = 100
使い方: python s3_1_all8.py <出力フォルダ>
"""
import itertools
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
W = {0: 4, 4: 3, 2: 2, 6: 2}
NAMED = {"3+3+2": "トレシージョ", "3+1+2+2": "ハバネラ", "2+1+2+1+2": "シンキージョ", "2+2+2+2": "均等"}


def w(p):
    return W.get(p, 1)


def score(ns):
    total = 0
    for s, l in ns:
        inside = [w(q) for q in range(s + 1, s + l)]
        if inside:
            total += max(0, max(inside) - w(s))
    return total


pats = []
for cuts in itertools.product([0, 1], repeat=7):
    onsets = [0] + [i + 1 for i, c in enumerate(cuts) if c]
    ends = onsets[1:] + [8]
    ns = list(zip(onsets, [e - s for s, e in zip(onsets, ends)]))
    g = "+".join(str(l) for _, l in ns)
    pats.append((len(ns), score(ns), g, ns))
pats.sort(key=lambda x: (x[0], x[1], [-s for s, _ in x[3]]))

# ---- 音 ----
Q = 60 / 100
S = Q / 4
BAR = 8 * S
GAP = 0.4
ONE = 2 * BAR + GAP  # 1つの分け方にかかる秒数


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 3.0) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


ev, starts = [], []
for i, (_, _, _, ns) in enumerate(pats):
    t = i * ONE
    starts.append(t)
    for bar in range(2):
        t0 = t + bar * BAR
        ev += [(t0 + p * S, 65.41, S * 1.5, 0.4 if p == 0 else 0.25) for p in (0, 4)]
        ev += [(t0 + s * S, 523.25, l * S * 0.95, 0.5) for s, l in ns]
total = len(pats) * ONE
y = np.zeros(int(RATE * (total + 1)))
for st, f, d, a in ev:
    x = pluck(f, d, a)
    i = int(RATE * st)
    y[i:i + len(x)] += x
wav = f"{out}/ex18-8の分け方128通りの音.wav"
_save(wav, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

# ---- 図 ----
COLS = 8
rows = (len(pats) + COLS - 1) // COLS
fig, ax = plt.subplots(figsize=(16, rows * 1.3 + 1.2))
CW, RH = 10.5, 1.0
RH = 1.45
prev_n = None
for i, (n, sc, g, ns) in enumerate(pats):
    c, r = i % COLS, i // COLS
    x0, y0 = c * CW, -r * RH
    for p in range(8):
        ax.add_patch(Rectangle((x0 + p, y0), 1, 0.4, facecolor="white", edgecolor="#dddddd", lw=0.5))
    ax.plot([x0 + 4, x0 + 4], [y0 - 0.03, y0 + 0.43], color="#888", lw=0.6, ls="--")
    for s, l in ns:
        cross = any(w(q) > w(s) for q in range(s + 1, s + l) if q % 4 == 0)  # 弱い位置で始まり、拍の頭をまたぐ
        ax.add_patch(Rectangle((x0 + s + 0.06, y0 + 0.06), l - 0.12, 0.28, facecolor="#d00000" if cross else "#4a7fd6"))
    m, sec = divmod(int(starts[i]), 60)
    col = "#000" if g not in NAMED else "#b00000"
    ax.text(x0, y0 + 0.95, f"{i + 1}番  {m}:{sec:02d}  点{sc}", fontsize=7.5, color=col)
    ax.text(x0, y0 + 0.55, g + (f"  {NAMED[g]}" if g in NAMED else ""), fontsize=7.5, color=col)
ax.text(0, 1.6, "8つの16分音符の分け方 128通り(2/4拍子の1小節)。音の数が少ない順、同じ音の数の中では点(ずれの目安)の小さい順。"
        "\n各升目の上は 番号、音 ex18 で鳴る時刻、点、分け方。赤 = 弱い位置で始まり、2拍目の頭をまたぐ音", fontsize=10)
ax.set_xlim(-0.3, COLS * CW)
ax.set_ylim(-rows * RH + 0.8, 2.3)
ax.axis("off")
fig.savefig(f"{out}/ex17-8の分け方128通り.png", dpi=130, bbox_inches="tight")
plt.close(fig)

from collections import Counter
print("合計", len(pats), "音の数ごと", sorted(Counter(p[0] for p in pats).items()), f"音の長さ {total / 60:.1f}分")
for n in range(1, 9):
    best = max((p for p in pats if p[0] == n), key=lambda p: p[1])
    print(n, "点が最大", best[2], best[1])
