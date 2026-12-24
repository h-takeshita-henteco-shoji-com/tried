"""段階5-0(#261)の座学: 調の色。12の調の長3度が、純正な長3度からどれだけずれるかを、2つの調律で比べる。

ex08-調ごとの長3度のずれ: ヴェルクマイスター第3(ウェル・テンペラメントの一つ。値は Wikipedia「Werckmeister temperament」英語版)と
  12平均律。鍵盤はドを基準に調律する。12の音それぞれを根音(和音のいちばん下の音)にした長3度(半音4つ上)の幅から、
  純正な長3度 5:4(386セント)を引いた値。セント ＝ 半音を100に分けた単位
(見送った #271 の s1_6_lecture.py の ex02 から、2つの調律だけを残した)
使い方: python s5_0_color.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
NAME = ["ド", "ド♯", "レ", "ミ♭", "ミ", "ファ", "ファ♯", "ソ", "ソ♯", "ラ", "シ♭", "シ"]
T = {
    "ヴェルクマイスター第3(1691年)": [0, 90.225, 192.180, 294.135, 390.225, 498.045, 588.270, 696.090, 792.180, 888.270, 996.090, 1092.180],
    "12平均律": [100.0 * k for k in range(12)],
}
JUST = 1200 * np.log2(5 / 4)
ORDER = [(7 * k) % 12 for k in range(12)]  # ド ソ レ ラ ミ シ ファ♯ ド♯ ソ♯ ミ♭ シ♭ ファ(5度ずつ)
fig, axes = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True)
for ax, (name, t), col in zip(axes, T.items(), ["#2a9d4b", "#4a7fd6"]):
    dev = [t[(a + 4) % 12] - t[a] + (1200 if a + 4 >= 12 else 0) - JUST for a in ORDER]
    ax.bar(range(12), dev, color=col)
    for k, d in enumerate(dev):
        ax.text(k, d + 1, f"+{d:.0f}", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 28)
    ax.set_ylabel("セント", fontsize=9)
    ax.set_title(name, loc="left", fontsize=11)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
axes[-1].set_xticks(range(12))
axes[-1].set_xticklabels([f"{NAME[a]}–{NAME[(a + 4) % 12]}" for a in ORDER], fontsize=9)
fig.suptitle("12の長3度が、純正な長3度(5:4)より何セント広いか(鍵盤はドを基準に調律)", fontsize=12)
fig.text(0.5, 0.01, "5度圏の順に並べた。両端がハ長調に近い調、中央が遠い調。棒が長いほど、和音が濁って聞こえる。セント ＝ 半音を100に分けた単位",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
fig.savefig(f"{out}/ex08-調ごとの長3度のずれ.png", dpi=120)
plt.close(fig)
print("ok")
