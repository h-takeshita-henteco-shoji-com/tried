"""段階1-3(#201): 三分損益法で、律管(音を決める竹の管)の長さから五音と十二律を求める。

黄鐘(こうしょう)の管の長さを 81 とする(『史記』律書の数)。
三分損一: 長さを 2/3 にする(3つに分けて1つ減らす。音は5度上がる)
三分益一: 長さを 4/3 にする(3つに分けて1つ増やす。音は4度下がる)
この2つを交互にくり返す。
  五音: 黄鐘 81(宮) → 林鐘 54(徴) → 太簇 72(商) → 南呂 48(羽) → 姑洗 64(角)
  十二律: さらに 応鐘、蕤賓、大呂、夷則、夾鐘、無射、仲呂 と続ける(応鐘→蕤賓→大呂 は2回続けて益一にする。音を1オクターブの中に収めるため)
音の高さは、管の長さに反比例するとして計算する(黄鐘をド4 ＝ 261.63Hz と置く。昔の黄鐘は決まった高さではない)。

ex01-三分損益法の管の長さ: 五音を求める手順を、管の長さの棒で描いた図
ex02-五音と十二律: 五音を求めた順 → 宮商角徴羽の順(低い順)→ 十二律を低い順。1音0.5秒、間に0.8秒の無音

使い方: python s1_3_sanfen.py <出力フォルダ>
"""
import subprocess
import sys
from fractions import Fraction as Fr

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
# 十二律を生む順(『史記』律書の一般的な順。蕤賓→大呂は益一)
ORDER = ["黄鐘", "林鐘", "太簇", "南呂", "姑洗", "応鐘", "蕤賓", "大呂", "夷則", "夾鐘", "無射", "仲呂"]
OPS = ["損", "益", "損", "益", "損", "益", "益", "損", "益", "損", "益"]  # 次の律へ進む操作
FIVE = {"黄鐘": "宮", "林鐘": "徴", "太簇": "商", "南呂": "羽", "姑洗": "角"}

lengths = {"黄鐘": Fr(81)}
for i, op in enumerate(OPS):
    a, b = ORDER[i], ORDER[i + 1]
    lengths[b] = lengths[a] * (Fr(2, 3) if op == "損" else Fr(4, 3))
freq = {k: C4 * float(Fr(81) / v) for k, v in lengths.items()}
for k in ORDER:
    print(k, lengths[k], round(float(lengths[k]), 2), round(freq[k], 1))

# 図: 五音
fig, ax = plt.subplots(figsize=(12, 6.5))
five = ORDER[:5]
for i, k in enumerate(five):
    L = float(lengths[k])
    y = 4 - i
    ax.barh(y, L, height=0.45, color="#c8a165", edgecolor="#6b4f2a")
    ax.text(-1, y, f"{i + 1}. {k}({FIVE[k]})", ha="right", va="center", fontsize=13)
    ax.text(L + 1, y, f"長さ {lengths[k]}", va="center", fontsize=12)
    if i:
        op = OPS[i - 1]
        ax.text(-1, y - 0.32, "前の長さ × 2/3(三分損一)" if op == "損" else "前の長さ × 4/3(三分益一)", ha="right", va="center",
                fontsize=9, color="#d00000" if op == "損" else "#1f5fbf")
ax.axvline(81 / 2, color="#999999", ls=":", lw=1)
ax.text(81 / 2, 4.6, "黄鐘の半分の長さ(1オクターブ上)", ha="center", fontsize=9, color="#777777")
ax.set_xlim(-30, 100)
ax.set_ylim(-0.7, 5.0)
ax.set_yticks([])
ax.set_xlabel("管の長さ(黄鐘を81とした数)")
ax.set_title("三分損益法: 管の長さを 2/3 にする・4/3 にする、を交互にくり返して五音を求める", loc="left", fontsize=13)
fig.text(0.5, 0.01, "宮商角徴羽を低い順に並べると、宮(81) 商(72) 角(64) 徴(54) 羽(48)。宮をドとすると、ド レ ミ ソ ラ にあたる", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex01-三分損益法の管の長さ.png", dpi=120)

gap = ([], 0.8)
gen = [(freq[k], 0.5) for k in five]
scale = [(freq[k], 0.5) for k in ["黄鐘", "太簇", "姑洗", "林鐘", "南呂"]] + [(C4 * 2, 0.5)]
twelve = [(f, 0.4) for f in sorted(freq.values())] + [(C4 * 2, 0.4)]
wav = write_wav(f"{out}/ex02-五音と十二律.wav", gen + [gap] + scale + [gap] + twelve + [([], 0.5)])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
