"""段階2-6(#209)の座学: 音楽の構造を、2つの層に分けて図にする。

ex18-音楽の構造: 左 ＝ 音の高さを決める層(音律 → 音階 → 調)、右 ＝ 時間の中で並べる層(動機 → 小楽節 → 大楽節 → 旋律 → 形式)。
  それぞれに、何を決めるかと、「ちょうちょう」での例を書く。調で決まった音を材料に、動機を作る
使い方: python s2_6_structure.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

LEFT = [
    ("音律", "1オクターブを、どの高さで区切るか", "12平均律(ピアノの12の鍵盤)"),
    ("音階", "区切った音から、どの音を選ぶか", "長音階(ド レ ミ ファ ソ ラ シ)"),
    ("調", "選んだ音のどれを主音(中心の音)にし、どの高さに置くか", "ハ長調(長音階で、ドが主音)"),
]
RIGHT = [
    ("動機(＝モチーフ)", "意味を持つ最小のまとまり。2小節", "ソミミ ファレレ"),
    ("小楽節", "動機2つ。4小節", "a ＝ ソミミ ファレレ ドレミファ ソソソ"),
    ("大楽節", "小楽節2つ。8小節。前楽節(問い)＋後楽節(答え)", "a ＋ a'"),
    ("旋律", "動機をくり返し、変えてつなげ、終わりの形を付けた音の流れ全体", "16小節の歌の節(ふし)全体"),
    ("形式", "まとまりを、くり返す・対比する・戻る、で並べた型", "二部形式(a a' b a')"),
]
C_L, C_R, C_T = "#cfe3ff", "#d9f2d0", "#333333"
fig, ax = plt.subplots(figsize=(13, 9))
ax.set_xlim(0, 13)
ax.set_ylim(0, 10)
ax.axis("off")


def box(x, y, w, h, title, desc, ex, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", facecolor=col, edgecolor="#333"))
    ax.text(x + 0.15, y + h - 0.3, title, fontsize=14, fontweight="bold", va="top", color=C_T)
    ax.text(x + 0.15, y + h - 0.78, desc, fontsize=10, va="top", color=C_T, linespacing=1.3)
    ax.text(x + 0.15, y + 0.15, "例: " + ex, fontsize=9.5, va="bottom", color="#1a4fa0")


def arrow(x0, y0, x1, y1, label=""):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=18, color="#555", lw=1.6))
    if label:
        ax.text((x0 + x1) / 2 + 0.1, (y0 + y1) / 2, label, fontsize=9, color="#555", va="center")


ax.text(2.9, 9.65, "音の高さを決める層(どの音を使うか)", ha="center", fontsize=13)
ax.text(9.6, 9.65, "時間の中で並べる層(どの順に鳴らすか)", ha="center", fontsize=13)
H, GAP = 1.45, 0.42
for i, (t, d, e) in enumerate(LEFT):
    y = 9.1 - (i + 1) * H - i * GAP
    box(0.3, y, 5.2, H, t, d, e, C_L)
    if i:
        arrow(2.9, y + H + GAP - 0.02, 2.9, y + H + 0.03, "選ぶ" if i == 1 else "中心を決める")
for i, (t, d, e) in enumerate(RIGHT):
    y = 9.1 - (i + 1) * (H * 0.92) - i * 0.28
    box(6.9, y, 5.5, H * 0.92, t, d, e, C_R)
    if i:
        arrow(9.6, y + H * 0.92 + 0.27, 9.6, y + H * 0.92 + 0.02, "2つ合わせる" if i in (1, 2) else ("つなげる" if i == 3 else "並べ方の型"))
# 調 → 動機
y_key = 9.1 - 3 * H - 2 * GAP + H / 2
y_mot = 9.1 - H * 0.92 + H * 0.46
ax.add_patch(FancyArrowPatch((5.55, y_key), (6.85, y_mot), arrowstyle="-|>", mutation_scale=20, color="#d00000", lw=2))
ax.text(5.6, y_key - 0.35, "調の音を\n材料にして\n動機を作る", fontsize=10, color="#d00000", va="top")
ax.text(0.3, 0.35, "終止 ＝ まとまりの終わり方。ソで止まると「問い」(半終止)、主音のドで止まると「答え」(完全終止)。形式の区切りは終止で決まる",
        fontsize=10)
ax.text(0.3, 0.75, "例はすべて「ちょうちょう」", fontsize=10, color="#1a4fa0")
fig.tight_layout()
fig.savefig(f"{out}/ex18-音楽の構造.png", dpi=120)
plt.close(fig)
print("ok")
