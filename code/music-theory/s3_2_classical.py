"""段階3-2(#211)の座学の補い: クラシックの打楽器の使い方と、8ビートの使い方を、同じ4小節で比べる。

和音は C | F | G | C。この回のために作った例で、曲の引用ではない。
上: ティンパニ。主音のドと、4度下の属音のソだけを、区切りの所で叩く。3小節目は、属音の連打で次の小節へ向かう
下: 8ビート。同じ形を、全部の小節でくり返す
ex09-クラシックと8ビート: 叩く位置の図　ex10-クラシックと8ビートの音: 上を2回 → 下を2回
速さは四分音符 = 100。音は合成。12平均律
使い方: python s3_2_classical.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from tone import RATE

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
DARK, RED, BLUE, GRAY, ORANGE = "#4a7fd6", "#d00000", "#9ecbff", "#cccccc", "#e08a00"
CHORDS = [("C", (0, 4, 7)), ("F", (-3, 0, 5)), ("G", (-1, 2, 7)), ("C", (0, 4, 7))]
# (拍の位置, 高さ, 大きさ)。高さは中央のドから半音いくつか。ド = -12、ソ = -17
TIMP = [(0, -12, 0.9), (8, -17, 0.6)] + [(8 + k / 4, -17, 0.25 + 0.035 * k) for k in range(1, 16)] + [(12, -12, 1.0), (14, -12, 0.8)]


def timpani(semi):
    t = np.arange(int(RATE * 1.4)) / RATE
    f = hz(semi)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in [(1, 1, 3), (1.5, 0.5, 4), (2, 0.35, 5)])
    return 0.6 * y * np.minimum(1, t / 0.004)


fig, ax = plt.subplots(figsize=(13, 5))


def row(y, label, hits, c, n=32):
    w = 16 / n
    for p in range(n):
        ax.add_patch(Rectangle((p * w, y), w, 0.5, facecolor=c if p in hits else "white", edgecolor=GRAY, lw=0.6))
    for b in range(5):
        ax.plot([b * 4] * 2, [y - 0.06, y + 0.56], color="#000", lw=1.8)
    ax.text(-0.2, y + 0.25, label, ha="right", va="center", fontsize=11)


for b, (name, _) in enumerate(CHORDS):
    ax.text(b * 4 + 0.1, 5.05, f"{b + 1}小節目　和音 {name}", fontsize=11, color="#444")
ax.text(0, 4.45, "クラシックの使い方の例: 区切りの所だけ、曲の主音(ド)と属音(ソ)を叩く", fontsize=11)
row(3.7, "ティンパニ ド", [0, 48, 56], DARK, 64)
row(3.15, "ティンパニ ソ", list(range(32, 48)), ORANGE, 64)
ax.text(0, 2.35, "8ビート: 同じ形を、全部の小節でくり返す", fontsize=11)
row(1.6, "ハイハット", list(range(32)), BLUE)
row(1.05, "バスドラム", [b * 8 + p for b in range(4) for p in (0, 4)], DARK)
row(0.5, "スネア", [b * 8 + p for b in range(4) for p in (2, 6)], RED)
ax.set_xlim(-2.4, 16.3)
ax.set_ylim(0.2, 5.4)
ax.axis("off")
fig.savefig(f"{out}/ex09-クラシックと8ビート.png", dpi=150, bbox_inches="tight")

t = Track(100)
at = 0
for kind in ("timp", "timp", "beat", "beat"):
    for b, (_, ch) in enumerate(CHORDS):
        for q in range(4):
            for s in ch:
                t.add(pluck(hz(s), 0.5), at + b * 4 + q, 0.16)
    if kind == "timp":
        for p, s, g in TIMP:
            t.add(timpani(s), at + p, g)
    else:
        for e in range(32):
            t.add(HAT, at + e / 2, 0.28 if e % 2 == 0 else 0.17)
        for b in range(16):
            t.add(KICK if b % 2 == 0 else SNARE, at + b, 0.85 if b % 2 == 0 else 0.5)
    at += 16 + (2 if kind == "timp" else 0)
t.save(f"{out}/ex10-クラシックと8ビートの音.wav")
