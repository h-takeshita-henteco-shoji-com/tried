"""段階1-4(#202): 22シュルティを、1オクターブの数直線と音で見る。

Wikipedia「Shruti (music)」の、となりどうしの音程の割り当て(プールナ 256/243、ニューナ 25/24、プラマーナ 81/80)から、
22個の位置の比を計算する(サ ＝ 0 番、オクターブ上のサ ＝ 22 番)。
  例: 7番 5/4(386.3セント、純正律のガ)、8番 81/64(407.8セント、ピタゴラス音律のガ)
平均律の12音の位置(100セントごと)と並べて描く。
ドローン(サとパ)は、タンプーラの役目をまねて、サ3 とパ3 を鳴らし続ける(タンプーラの音そのものではない)。

ex01-22シュルティの図: 22個の位置と比、平均律の12音、ヤマンで使う7音の候補
ex02-ガの3つの高さ: サとパのドローンの上で、サ→ガを3通りに(平均律 400、22シュルティの7番 386.3、8番 407.8セント)。各3秒、間に0.8秒の無音
ex03-ミーンド: ドローンの上で、レ→ガ を 飛び移る → 0.4秒かけて滑らかに移る(ミーンドのまね)。間に0.8秒の無音

使い方: python s1_4_shruti.py <出力フォルダ>
"""
import math
import subprocess
import sys
from fractions import Fraction as Fr

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
SA = 220.0  # サの高さ(この演奏の高さではない。聴きやすい高さに置いた)
P, N, M = Fr(256, 243), Fr(25, 24), Fr(81, 80)
STEP = {**{a: P for a in [0, 4, 8, 12, 13, 17, 21]}, **{a: N for a in [2, 6, 10, 15, 19]},
        **{a: M for a in [1, 3, 5, 7, 9, 11, 14, 16, 18, 20]}}
pos = [Fr(1)]
for i in range(22):
    pos.append(pos[-1] * STEP[i])
cents = [1200 * math.log2(r) for r in pos]

# 図
fig, ax = plt.subplots(figsize=(14, 5.5))
for k in range(13):
    ax.plot([k * 100] * 2, [-0.6, -0.1], color="#1f5fbf", lw=2)
    ax.text(k * 100, -0.85, ["サ", "", "レ", "", "ガ", "マ", "", "パ", "", "ダ", "", "ニ", "サ"][k] or "・", ha="center", fontsize=10, color="#1f5fbf")
ax.text(-40, -0.35, "平均律\n(12音)", ha="right", va="center", fontsize=10, color="#1f5fbf")
yaman = {0: "サ", 4: "レ", 7: "ガ", 11: "マ♯", 13: "パ", 17: "ダ", 20: "ニ", 22: "サ"}
for i, (r, c) in enumerate(zip(pos, cents)):
    col = "#d00000" if i in (7, 8) else "#333333"
    ax.plot([c] * 2, [0.1, 0.6], color=col, lw=2)
    ax.text(c, 0.68 + (0.42 if i % 2 else 0), f"{i}\n{r.numerator}/{r.denominator}" if r.denominator > 1 else f"{i}\n{r.numerator}",
            ha="center", va="bottom", fontsize=8, color=col)
ax.text(-40, 0.35, "22シュルティ", ha="right", va="center", fontsize=10)
ax.annotate("7番 5/4(386.3)＝純正律のガ\n8番 81/64(407.8)＝ピタゴラス音律のガ", xy=(397, 0.62), xytext=(470, 1.75), fontsize=10, color="#d00000",
            arrowprops=dict(arrowstyle="->", color="#d00000"))
ax.axhline(0, color="#cccccc", lw=0.8)
ax.set_xlim(-160, 1240)
ax.set_ylim(-1.1, 2.2)
ax.set_yticks([])
ax.set_xlabel("サからの高さ(セント)")
ax.set_title("22シュルティ: 1オクターブを、大きさの違う22の音程に分ける(となりの比は 256/243、25/24、81/80 の3種類)", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex01-22シュルティの図.png", dpi=120)


def tone(freqs, sec, glide=None):
    """freqs は鳴らし続ける音の並び。glide ＝ (f0, f1, 始め, 長さ) なら、その音の高さを途中で滑らかに変える。"""
    t = np.arange(int(RATE * sec)) / RATE
    y = np.zeros_like(t)
    for f in freqs:
        for k in range(1, 7):
            y += np.sin(2 * np.pi * f * k * t) / k ** 1.5
    if glide:
        f0, f1, st, ln = glide
        f = np.where(t < st, f0, np.where(t > st + ln, f1, f0 + (f1 - f0) * (t - st) / ln))
        ph = np.cumsum(f) / RATE
        for k in range(1, 7):
            y += 1.5 * np.sin(2 * np.pi * k * ph) / k ** 1.5
    return y * np.clip(np.minimum(t / 0.05, (sec - t) / 0.1), 0, 1)


drone = [SA / 2, SA * 3 / 4]  # サ(1オクターブ下)とパ(その5度上)
gap = np.zeros(int(RATE * 0.8))
parts = []
for c in (400.0, cents[7], cents[8]):
    ga = SA * 2 ** (c / 1200)
    parts += [tone(drone + [SA, ga], 3.0), gap]
y = np.concatenate(parts)
wav = f"{out}/ex02-ガの3つの高さ.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

re, ga = SA * 9 / 8, SA * 5 / 4
jump = tone(drone, 3.0, glide=(re, ga, 1.4, 0.001))
meend = tone(drone, 3.0, glide=(re, ga, 1.2, 0.4))
y = np.concatenate([jump, gap, meend, gap])
wav = f"{out}/ex03-ミーンド.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
