"""段階2-6(#209)の座学: 二部形式以外の形式を、部分の並びで見比べる。

ex13-いろいろな形式: 一部形式、二部形式、三部形式、複合三部形式、ロンド形式(小ロンド)、変奏曲、ソナタ形式、
  32小節形式(AABA)、12小節のブルース、段物(六段の調)。同じ記号 ＝ 同じ旋律(' ＝ 少し変えたもの)
箱の幅は目安で、小節数の比ではない
使い方: python s2_6_forms.py <出力フォルダ>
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

COL = {"A": "#cfe3ff", "B": "#ffe2b3", "C": "#d9f2d0", "D": "#f3d1e6", "展": "#ffd0d0", "変": "#e6e0ff", "段": "#e8e8e8"}
# (名前, 説明, [(幅, 記号, 色の鍵)])
FORMS = [
    ("一部形式", "大楽節1つ(8小節)", [(8, "a a'", "A")]),
    ("二部形式", "大楽節2つ(16小節)", [(8, "A(a a')", "A"), (8, "B(b a')", "B")]),
    ("三部形式", "A B A(24小節の例)", [(8, "A", "A"), (8, "B", "B"), (8, "A", "A")]),
    ("複合三部形式", "各部が二部・三部形式。中間部はトリオ", [(8, "主部 A B A", "A"), (8, "トリオ C D C", "C"), (8, "主部 A B A", "A")]),
    ("小ロンド形式", "同じ主題 A を、違う旋律をはさんでくり返す", [(5, "A", "A"), (4, "B", "B"), (5, "A", "A"), (4, "C", "C"), (6, "A", "A")]),
    ("変奏曲", "主題を、リズム・和声・飾りを変えてくり返す", [(4, "主題", "A")] + [(4, f"変奏{k}", "変") for k in range(1, 6)]),
    ("ソナタ形式", "2つの主題を示し、展開し、主調で再現する", [(8, "提示部 第1主題・第2主題", "A"), (8, "展開部", "展"), (8, "再現部(主調で)", "A")]),
    ("32小節形式", "AABA。B はブリッジ(8小節ずつ)", [(6, "A", "A"), (6, "A", "A"), (6, "B", "B"), (6, "A", "A")]),
    ("12小節のブルース", "歌詞は AAB(4小節ずつ)", [(4, "A", "A"), (4, "A", "A"), (4, "B", "B")]),
    ("段物(六段の調)", "同じ長さの段(104拍)を6つ", [(4, f"{k}段", "段") for k in ["初", "二", "三", "四", "五", "六"]]),
]
fig, ax = plt.subplots(figsize=(12, 8.4))
for i, (name, desc, parts) in enumerate(FORMS):
    y = len(FORMS) - i
    ax.text(-0.4, y + 0.45, name, ha="right", va="center", fontsize=11)
    ax.text(-0.4, y + 0.12, desc, ha="right", va="center", fontsize=8, color="#555")
    x = 0
    for w, label, key in parts:
        ax.add_patch(FancyBboxPatch((x + 0.08, y), w - 0.16, 0.62, boxstyle="round,pad=0.02",
                                    facecolor=COL[key], edgecolor="#333"))
        ax.text(x + w / 2, y + 0.31, label, ha="center", va="center", fontsize=9)
        x += w
ax.text(12, 0.35, "同じ色・同じ記号 ＝ 同じ旋律(' ＝ 少し変えたもの)。箱の幅は目安で、小節数の比ではない",
        ha="center", fontsize=9.5)
ax.set_xlim(-9.5, 25)
ax.set_ylim(0.1, len(FORMS) + 0.9)
ax.axis("off")
fig.tight_layout()
fig.savefig(f"{out}/ex13-いろいろな形式.png", dpi=120)
plt.close(fig)
print("ok")
