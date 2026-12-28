"""段階3-2(#211)の座学の補い: 8ビートの3つの楽器と、弱い拍の強調が、どこから来てドラムセットで合わさったか。

ex08-打楽器の流れ: 楽器ごとの横の列を、左(古い)から右(新しい)へ並べ、右端で合わせる
使い方: python s3_2_percussion.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

LANES = [
    ("バスドラム", "#4a7fd6", ["ダウル\n(トルコの大きな太鼓)", "1720年代から\nヨーロッパの軍楽隊と\nオーケストラへ", "1909年\n足で踏むペダルの特許"]),
    ("ハイハット", "#e08a00", ["紀元前の西アジアの\nシンバル", "トルコの軍楽隊から\nヨーロッパへ", "1926年ごろ\n足で開閉するスタンド"]),
    ("スネア", "#d00000", ["14世紀ごろの\nヨーロッパのタボル\n(響き線のある太鼓)", "15〜16世紀\nスイスの傭兵。\n軍隊の合図の太鼓", "1800年代の終わり\n1人でバスドラムと\n一緒に叩く"]),
    ("踊りと\nリズム", "#3b8f4a", ["西アフリカの\n輪になる踊りと太鼓", "1817年\nニューオーリンズの\nコンゴ・スクエア", "1800年代の終わり\nブラスバンドの行進と\n合わさる"]),
]
X, BW, BH = [1.5, 4.9, 8.3], 2.9, 1.25
fig, ax = plt.subplots(figsize=(14.5, 6.6))


def box(x, y, w, h, text, c, fs=10):
    ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.04", facecolor="white", edgecolor=c, lw=2))
    ax.text(x + w / 2, y, text, ha="center", va="center", fontsize=fs)


def arrow(a, b, c):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=c, lw=1.8))


for i, (name, c, steps) in enumerate(LANES):
    y = 5.4 - i * 1.6
    ax.text(1.2, y, name, ha="right", va="center", fontsize=12, color=c, fontweight="bold")
    for x, s in zip(X, steps):
        box(x, y, BW, BH, s, c)
    arrow((X[0] + BW + 0.06, y), (X[1] - 0.06, y), c)
    arrow((X[1] + BW + 0.06, y), (X[2] - 0.06, y), c)
    arrow((X[2] + BW + 0.06, y), (12.0, 3.0 + (y - 3.0) * 0.25), c)
box(12.1, 3.0, 2.3, 1.7, "1920年代\nニューオーリンズで\nドラムセットができる", "#333")
arrow((13.25, 2.1), (13.25, 1.35), "#333")
box(12.1, 0.75, 2.3, 1.1, "1950年代\n8ビートが\nロックへ", "#333")
ax.text(7.2, 6.35, "左ほど古い(横の間隔は、年の長さとは合わせていない)", ha="center", fontsize=10, color="#666")
ax.set_xlim(-0.1, 14.7)
ax.set_ylim(-0.1, 6.6)
ax.axis("off")
fig.savefig(f"{out}/ex08-打楽器の流れ.png", dpi=150, bbox_inches="tight")
