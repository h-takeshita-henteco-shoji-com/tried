"""段階1-3(#201): 京房の六十律と、朱載堉の平均律を、黄鐘からのずれ(セント)で見る。

三分損益法(5度 ＝ 3/2)を k 回くり返した音を、1オクターブの中にたたみ、黄鐘からのずれをセントで表す(-600〜+600)。
  k ＝ 12 は 執始(しっし)。黄鐘より約23.46セント高い(ピタゴラス・コンマ)
  k ＝ 53 は 色育(しきいく)。黄鐘より約3.62セント高い(メルカトルのコンマ)
朱載堉の平均律は、1オクターブを12の等しい段に分け、1段ごとに周波数を 2^(1/12) 倍にする。12段でちょうど2倍。

ex03-京房と朱載堉の図: 上に k ＝ 1〜60 のずれ、下に十二律の三分損益法と平均律の差
ex04-黄鐘に戻る音: 黄鐘と、次の音を同時に5秒ずつ、間に0.8秒の無音
  1. 黄鐘＋執始(k＝12)  2. 黄鐘＋色育(k＝53)  3. 黄鐘＋平均律で12段上がって1オクターブ下げた音(黄鐘と同じ高さ)

使い方: python s1_3_jingfang_zhu.py <出力フォルダ>
"""
import math
import subprocess
import sys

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
F5 = 1200 * math.log2(1.5)


def dev(k):
    c = (k * F5) % 1200
    return c - 1200 if c > 600 else c


fig, axes = plt.subplots(2, 1, figsize=(12, 9))
ax = axes[0]
ks = list(range(1, 61))
ds = [dev(k) for k in ks]
ax.scatter(ks, ds, s=14, color="#999999")
for k, col, lab in [(12, "#d00000", "12回目 執始 +23.46セント\n(ピタゴラス・コンマ)"), (53, "#1f5fbf", "53回目 色育 +3.62セント\n(メルカトルのコンマ)")]:
    ax.scatter([k], [dev(k)], s=60, color=col, zorder=3)
    ax.annotate(lab, (k, dev(k)), xytext=(k - (14 if k > 40 else -2), 330), fontsize=11, color=col,
                arrowprops=dict(arrowstyle="->", color=col))
ax.axhline(0, color="black", lw=0.8)
ax.set_xlim(0, 61)
ax.set_ylim(-650, 650)
ax.set_xlabel("三分損益法をくり返した回数")
ax.set_ylabel("黄鐘からのずれ(セント)")
ax.set_title("1. 京房の六十律: 53回目で、黄鐘にとても近い音(色育)にたどり着く", loc="left", fontsize=13)

ax = axes[1]
names = ["黄鐘", "大呂", "太簇", "夾鐘", "姑洗", "仲呂", "蕤賓", "林鐘", "夷則", "南呂", "無射", "応鐘"]
# 三分損益法の十二律(低い順)は、5度を k 回積んだ音。半音 n の律は k ＝ 7n mod 12(ただし仲呂は -1 回 ＝ 11回積んだ音)
pyth = []
for n in range(12):
    k = (7 * n) % 12
    pyth.append(((k * F5) % 1200) - n * 100)
ax.bar(range(12), pyth, color=["#d00000" if v > 0 else "#1f5fbf" for v in pyth])
for i, v in enumerate(pyth):
    ax.text(i, v + (1.5 if v >= 0 else -4), f"{v:+.1f}", ha="center", fontsize=9)
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(range(12), names)
ax.set_ylim(-10, 28)
ax.set_ylabel("平均律との差(セント)")
ax.set_title("2. 朱載堉の平均律(1584年)と比べた、三分損益法の十二律のずれ(0の線が平均律)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex03-京房と朱載堉の図.png", dpi=120)

f12 = C4 * 2 ** (dev(12) / 1200)
f53 = C4 * 2 ** (dev(53) / 1200)
print(f"執始 {f12:.2f}Hz うなり {f12 - C4:.2f}  色育 {f53:.2f}Hz うなり {f53 - C4:.2f}")
gap = ([], 0.8)
wav = write_wav(f"{out}/ex04-黄鐘に戻る音.wav", [([C4, f12], 5.0), gap, ([C4, f53], 5.0), gap, ([C4, C4], 5.0), ([], 0.5)])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
