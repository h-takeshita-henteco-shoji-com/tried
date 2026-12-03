"""段階0-1(#190): 12平均律を説明する図と音。

純正な5度(1.5倍)だけで12の鍵を調律すると(ピタゴラス音律)、
12個の5度のうち11個はぴったり1.5倍になるが、残りの1個(ソ♯→ミ♭)に、ずれがまとめて押し込まれる。
12平均律は、このずれを12個の5度に均等に配る。どの5度も、ほんの少しずつずれる。

ex26 図: 鍵ごとの5度の「うなり」の回数(1秒あたり)。左がピタゴラス音律、右が12平均律
ex26 音: ピタゴラス音律の5度を12個 → 12平均律の5度を12個
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from tone import write_wav

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
NAMES = ["ド", "ド♯", "レ", "ミ♭", "ミ", "ファ", "ファ♯", "ソ", "ソ♯", "ラ", "シ♭", "シ"]

# ピタゴラス音律: ミ♭から5度を11回積む(ミ♭ シ♭ ファ ド ソ レ ラ ミ シ ファ♯ ド♯ ソ♯)
chain = [3, 10, 5, 0, 7, 2, 9, 4, 11, 6, 1, 8]  # 半音の番号
pyth = {}
r = 1.0
for k in chain:
    pyth[k] = r
    r *= 1.5
    while r >= 2:
        r /= 2
base = pyth[0]
pyth = {k: C4 * v / base for k, v in pyth.items()}  # ドを C4 にそろえる
for k, v in pyth.items():  # すべての音を C4〜C5 のオクターブに収める
    while v < C4 * 0.999:
        v *= 2
    while v >= 2 * C4 * 0.999:
        v /= 2
    pyth[k] = v
equal = {k: C4 * 2 ** (k / 12) for k in range(12)}


def fifth(tuning, k):
    """鍵 k の上の5度(半音7つ上)の2音"""
    lo = tuning[k]
    j = (k + 7) % 12
    hi = tuning[j] * (2 if k + 7 >= 12 else 1)
    return lo, hi


beats = {}
for name, tuning in (("ピタゴラス音律", pyth), ("12平均律", equal)):
    beats[name] = [abs(3 * lo - 2 * hi) for lo, hi in (fifth(tuning, k) for k in range(12))]

# 音: 5度を、鍵ごとに1.2秒ずつ
notes = []
for tuning in (pyth, equal):
    for k in chain:
        notes.append((list(fifth(tuning, k)), 1.2))
        notes.append(([], 0.15))
    notes.append(([], 1.5))
write_wav(f"{out}/ex26-ピタゴラス音律と12平均律の5度.wav", notes)

# 図
fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True)
order = chain
for ax, (name, color) in zip(axes, (("ピタゴラス音律", "#1f5fbf"), ("12平均律", "#e07b00"))):
    vals = [beats[name][k] for k in order]
    labels = [f"{NAMES[k]}\n↓\n{NAMES[(k + 7) % 12]}" for k in order]
    bars = ax.bar(range(12), vals, color=[("#d00000" if v > 5 else color) for v in vals])
    ax.set_xticks(range(12))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_title(name, fontsize=13)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.2, f"{v:.1f}", ha="center", fontsize=8)
axes[0].set_ylabel("1秒あたりのうなりの回数")
fig.suptitle("12個の5度のうなり。ピタゴラス音律は1か所にまとめて大きく、12平均律は12か所に少しずつ", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex26-ピタゴラス音律と12平均律の5度.png", dpi=200)
print({k: [round(x, 2) for x in v] for k, v in beats.items()})
