"""段階1-6(#271)の座学: 西洋の鍵盤の音律の年表。

ex05-鍵盤の音律の年表: ピタゴラス音律(中世。#200)→ 中全音律(16世紀初め〜18世紀初め)→ ウェル・テンペラメント → 12平均律。
  出来事は log.md の座学に書いた出典による
使い方: python s1_6_history.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

SPANS = [  # (始め, 終わり, 名前, 色, 段)
    (1300, 1500, "ピタゴラス音律が中心(#200)", "#c77c00", 0),
    (1500, 1720, "中全音律がよく使われる", "#d00000", 1),
    (1680, 1850, "ウェル・テンペラメント", "#2a9d4b", 2),
    (1850, 2000, "12平均律が広まる(家庭用ピアノの大量生産)", "#4a7fd6", 3),
]
EVENTS = [
    (1523, "アーロンが中全音律の調律の手引きを書く", 1),
    (1584, "朱載堉が12平均律の数値を示す(中国。#201)", 4),
    (1585, "ステヴィンが2の12乗根の求め方を書く(出版は1884年)", 5),
    (1691, "ヴェルクマイスターが「良い調律」を示す", 2),
    (1722, "バッハ『平均律クラヴィーア曲集』第1巻", 6),
]
fig, ax = plt.subplots(figsize=(12, 5.2))
for a, b, name, col, row in SPANS:
    ax.barh(row, b - a, left=a, height=0.55, color=col, alpha=0.35, edgecolor=col)
    ax.text(a + 6, row, name, va="center", fontsize=10)
for year, text, row in EVENTS:
    y = row + 0.42 if row < 4 else row
    ax.plot(year, y, "v" if row < 4 else "o", color="#333", ms=7, zorder=3)
    ax.text(year + 5, y + (0.12 if row < 4 else 0), f"{year} {text}", fontsize=9.5, va="center")
ax.set_xlim(1290, 2010)
ax.set_ylim(6.7, -0.7)
ax.set_yticks([])
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
ax.set_xlabel("年")
fig.text(0.5, 0.01, "帯の始めと終わりは目安。12平均律がいつ鍵盤の標準になったかは、研究者のあいだでも定まっていない(20世紀以降に主流になったとされる)",
         ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex05-鍵盤の音律の年表.png", dpi=120)
plt.close(fig)
print("ok")
