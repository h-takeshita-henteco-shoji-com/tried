"""段階0-2(#191): 音の長さの書き方が決まっていった流れを、年表の図にする。

事実は #191 の log.md「リズムの歴史(Webで確かめた内容)」にあるものだけ。
ex18: 年表。12〜14世紀に出来事が集まるので、年の比ではなく等間隔に並べる
"""
import sys

import matplotlib.pyplot as plt
from matplotlib import font_manager

out = sys.argv[1] if len(sys.argv) > 1 else "out"
font_manager.fontManager.addfont("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc")
plt.rcParams["font.family"] = "Hiragino Sans"

EVENTS = [  # (年, 見出し, 説明, 段)
    (900, "グレゴリオ聖歌\n(9世紀〜)", "楽譜に音の長さを\nはっきり書かない", 1),
    (1200, "ノートルダム楽派\n(1170〜1250年ごろ)", "声部をそろえるため\n長短の型を6つ決める", -1),
    (1265, "フランコ\n(1250〜1280年ごろ)", "音符の形で\n長さを表す", 1),
    (1322, "ヴィトリ「アルス・ノヴァ」\n(1322年ごろ)", "2つに分けることも認める\n3分割は円、2分割は半円", -1),
    (1650, "小節線\n(17〜18世紀)", "同じ長さごとに\n小節線を引く", 1),
    (1815, "メトロノーム\n(1815年)", "速さを\n数字で書ける", -1),
    (1913, "春の祭典\n(1913年)", "小節ごとに\n拍子が変わる", 1),
]
fig, ax = plt.subplots(figsize=(14, 6), dpi=150)
ax.axhline(0, color="#555", lw=2)
for x, (year, head, body, side) in enumerate(EVENTS):
    y = 1.0 * side
    year = x
    ax.plot([year, year], [0, y * 0.55], color="#999", lw=1)
    ax.plot(year, 0, "o", color="#2a6fdb", ms=9)
    va = "bottom" if side > 0 else "top"
    ax.text(year, y * 0.6, head, ha="center", va=va, fontsize=12, fontweight="bold", color="#222")
    ax.text(year, y * (1.25 if side > 0 else 1.3), body, ha="center", va=va, fontsize=11, color="#444")
ax.annotate("", xy=(len(EVENTS) - 0.4, 0), xytext=(len(EVENTS) - 0.6, 0), arrowprops=dict(arrowstyle="->", color="#555", lw=2))
ax.set_xlim(-0.6, len(EVENTS) - 0.4)
ax.set_ylim(-2.3, 2.3)
ax.axis("off")
ax.set_title("音の長さの書き方が決まっていった流れ", fontsize=16, pad=12)
fig.tight_layout()
path = f"{out}/ex18-音の長さの書き方の年表.png"
fig.savefig(path, facecolor="white")
print(path)
