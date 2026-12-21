"""段階2-1(#204): 「レから始まる曲＝ドリア旋法」ではないことを示す図と音。

旋法を決めるのは、(1) メロディーが最後に落ち着く中心の音(終止音)と、(2) 使う音の並び(中心から見た全音・半音の順)。
弾き始めの音では決まらない。

ex13-旋法を決める2つの条件: 3つのメロディーの例
  例A: レで始まり、ドで終わる。白鍵だけ → 中心はド、並びは 全全半全全全半 → イオニア旋法
  例B: ソで始まり、レで終わる。白鍵だけでシを使う → 中心はレ、並びは 全半全全全半全 → ドリア旋法
  例C: レで始まり、レで終わる。シの代わりにシ♭を使う → 中心はレ、並びは 全半全全半全全 → エオリア旋法(ドリアではない)
ex14-ミ♭のドリア旋法: 「So What」の17〜24小節目の E♭ ドリア。ミ♭を中心に 全半全全全半全 で選ぶと黒鍵が入る
ex15-3つの例の音: 例A → 例B → 例C(中心の音を鳴らし続けない。最後の音で中心が分かるように)

使い方: python s2_1_center.py <出力フォルダ>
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

NAME = {0: "ド", 2: "レ", 4: "ミ", 5: "ファ", 7: "ソ", 9: "ラ", 10: "シ♭", 11: "シ", 12: "ド", 14: "レ", 16: "ミ"}
EX = [("例A", [2, 4, 5, 4, 2, 11 - 12, 0], "レで始まり、ドで終わる。白鍵だけ", "中心はド → イオニア旋法"),
      ("例B", [7, 9, 11, 9, 7, 4, 5, 2], "ソで始まり、レで終わる。白鍵だけ(シを使う)", "中心はレ、シを使う → ドリア旋法"),
      ("例C", [2, 4, 5, 7, 10, 9, 7, 5, 4, 2], "レで始まり、レで終わる。シ♭を使う", "中心はレ、シ♭を使う → エオリア旋法")]
NAME[-1] = "シ(下)"

fig, ax = plt.subplots(figsize=(14, 7))
for r, (tag, mel, desc, res) in enumerate(EX):
    y = 2 - r
    ax.text(0, y + 0.25, tag, fontsize=13, weight="bold")
    for i, s in enumerate(mel):
        x = 1.2 + i * 0.85
        first, last = i == 0, i == len(mel) - 1
        fc = "#ffe4b5" if last else ("#e8e8e8" if first else "white")
        ax.add_patch(Rectangle((x, y), 0.75, 0.5, facecolor=fc, edgecolor="#333"))
        ax.text(x + 0.37, y + 0.25, NAME[s], ha="center", va="center", fontsize=11,
                color="#1f5fbf" if s == 10 else "#333")
    ax.text(1.2, y - 0.2, desc, fontsize=10, color="#555")
    ax.text(10.4, y + 0.25, res, fontsize=12, va="center", color="#b05a00")
ax.text(1.2, 2.95, "灰色 ＝ 弾き始めの音、橙色 ＝ 最後に落ち着く音(中心の音)", fontsize=10)
ax.set_xlim(-0.2, 15.5)
ax.set_ylim(-0.6, 3.2)
ax.axis("off")
ax.set_title("旋法を決めるのは、弾き始めの音ではなく、(1) 最後に落ち着く中心の音と (2) 使う音の並び", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex13-旋法を決める2つの条件.png", dpi=120)

# ex14: E♭ ドリア。1オクターブ半の鍵盤(半音の番号 0=ド)
WHITE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド", "レ", "ミ", "ファ"]
BLACK = {1: "レ♭", 3: "ミ♭", 6: "ソ♭", 8: "ラ♭", 10: "シ♭", 13: "レ♭", 15: "ミ♭"}
steps = [2, 1, 2, 2, 2, 1, 2]
sel = [3]
for st in steps:
    sel.append(sel[-1] + st)
fig, ax = plt.subplots(figsize=(13, 5.5))
for i, s in enumerate(WHITE):
    ax.add_patch(Rectangle((i, 0), 1, 3, facecolor="#ffe4b5" if s in sel else "white", edgecolor="#333", zorder=1))
    ax.text(i + 0.5, 0.3, WN[i], ha="center", fontsize=11, zorder=3)
for s, nm in BLACK.items():
    i = WHITE.index(s - 1)
    ax.add_patch(Rectangle((i + 0.7, 1.2), 0.6, 1.8, facecolor="#e07b00" if s in sel else "#222", zorder=2))
    ax.text(i + 1.0, 3.15, nm, ha="center", fontsize=9, color="#e07b00" if s in sel else "#555")
for k, s in enumerate(sel):
    ax.text(0, -0.5 - 0 * k, "", fontsize=1)
labels = ["ミ♭", "ファ", "ソ♭", "ラ♭", "シ♭", "ド", "レ♭", "ミ♭"]
ax.text(0, -0.6, "ミ♭から 全・半・全・全・全・半・全 で選ぶと: " + " → ".join(labels), fontsize=11)
ax.set_xlim(-0.2, 11.2)
ax.set_ylim(-1.0, 3.6)
ax.axis("off")
ax.set_title("ミ♭を中心にしたドリア旋法(「So What」の17〜24小節目)。並びが同じなら、黒鍵を使ってもドリア旋法", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex14-ミ♭のドリア旋法.png", dpi=120)

# ex15
C4 = 261.63


def tone(freq, sec):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


parts = []
for _, mel, _, _ in EX:
    parts += [np.concatenate([tone(C4 * 2 ** (s / 12), 0.5) for s in mel[:-1]] + [tone(C4 * 2 ** (mel[-1] / 12), 1.5)]), np.zeros(RATE)]
w = f"{out}/ex15-3つの例の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print(sel)
