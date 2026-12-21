"""段階2-1(#204): 旋法の名前の由来と、中世の8つの旋法の図。

ex18-名前のずれ: 同じ白鍵の並びに、古代ギリシャと中世以後で違う名前が付いている例(4つ)
  レから: 古代ギリシャ「フリギア」/ 今「ドリア」  ミから: 古代「ドリア」/ 今「フリギア」
  ドから: 古代「リディア」(イオニアと同じ並び)/ 今「イオニア」  シから: 古代「ミクソリディア」/ 今「ロクリア」
  (Wikipedia「Dorian mode」「Phrygian mode」「Lydian mode」「Mixolydian mode」英語版)
ex19-中世の8つの旋法とグラレアヌスの4つ: 番号、終止音、正格・変格、名前

使い方: python s2_1_names.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]

ROWS = [(1, "フリギア", "ドリア"), (2, "ドリア", "フリギア"), (0, "リディア", "イオニア"), (6, "ミクソリディア", "ロクリア")]
fig, ax = plt.subplots(figsize=(14, 7.5))
ax.text(-0.2, 4.6, "白鍵の並び", fontsize=11, ha="right")
ax.text(8.7, 4.6, "古代ギリシャの名前", fontsize=11, color="#7a3fbf")
ax.text(11.6, 4.6, "中世以後・今の名前", fontsize=11, color="#1f5fbf")
for r, (st, greek, modern) in enumerate(ROWS):
    y = 3.4 - r * 1.1
    for k in range(8):
        ax.add_patch(Rectangle((k, y), 0.95, 0.7, facecolor="#ffe4b5" if k in (0, 7) else "white", edgecolor="#333"))
        ax.text(k + 0.47, y + 0.35, WN[(st + k) % 7], ha="center", va="center", fontsize=11)
    ax.text(-0.2, y + 0.35, f"{WN[st]}から", ha="right", va="center", fontsize=11)
    ax.text(8.7, y + 0.35, greek, va="center", fontsize=13, color="#7a3fbf")
    ax.text(11.6, y + 0.35, modern, va="center", fontsize=13, color="#1f5fbf")
ax.text(0, -0.9, "名前の取り違えは、9世紀の理論書『アリア・ムジカ』と、その注釈『ノーヴァ・エクスポジティオ』で起きた。\n"
        "古代の名前は、もともと音階ではなく、音の高さをずらす「調」の名前だった(プトレマイオス2世紀、ボエティウス)", fontsize=10)
ax.set_xlim(-1.6, 14.6)
ax.set_ylim(-1.3, 5.0)
ax.axis("off")
ax.set_title("同じ白鍵の並びでも、古代ギリシャと中世以後で名前が違う(白鍵だけで弾いたときの並び)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex18-名前のずれ.png", dpi=120)

MODES = [(1, "レ", "正格", "ドリア"), (2, "レ", "変格", "ヒポドリア"), (3, "ミ", "正格", "フリギア"), (4, "ミ", "変格", "ヒポフリギア"),
         (5, "ファ", "正格", "リディア"), (6, "ファ", "変格", "ヒポリディア"), (7, "ソ", "正格", "ミクソリディア"), (8, "ソ", "変格", "ヒポミクソリディア"),
         (9, "ラ", "正格", "エオリア"), (10, "ラ", "変格", "ヒポエオリア"), (11, "ド", "正格", "イオニア"), (12, "ド", "変格", "ヒポイオニア")]
fig, ax = plt.subplots(figsize=(13, 8))
hdr = ["番号", "終止音", "正格・変格", "名前"]
xs = [0, 1.6, 3.4, 5.6]
for x, h in zip(xs, hdr):
    ax.text(x, 12.6, h, fontsize=12, weight="bold")
for i, (n, fin, kind, nm) in enumerate(MODES):
    y = 11.6 - i
    col = "#333" if n <= 8 else "#b05a00"
    if n % 2 == 1:
        ax.add_patch(Rectangle((-0.2, y - 1.25), 9.4, 2.0, facecolor="#f4f4f4" if (n // 2) % 2 == 0 else "white", edgecolor="none", zorder=0))
    for x, v in zip(xs, [f"第{n}旋法", fin, kind, nm]):
        ax.text(x, y, v, fontsize=12, color=col)
ax.text(9.6, 8.0, "中世の8つ\n番号で分ける体系の最古の本: 795〜800年ごろ\nギリシャの名前を当てたのは9世紀の理論書\n\n正格: 音域が終止音から上へ\n変格: 終止音をはさむ\n「ヒポ」はギリシャ語で「下」", fontsize=11, va="center")
ax.text(9.6, 1.5, "1547年 グラレアヌスが\n足した4つ(橙色)", fontsize=11, color="#b05a00", va="center")
ax.set_xlim(-0.4, 14)
ax.set_ylim(-0.6, 13.2)
ax.axis("off")
ax.set_title("中世の教会旋法(第1〜第8)と、グラレアヌスが足した4つ(第9〜第12)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex19-中世の8つの旋法とグラレアヌスの4つ.png", dpi=120)
print("ok")
