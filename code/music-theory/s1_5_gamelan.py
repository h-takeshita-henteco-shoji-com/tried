"""段階1-5(#203): ガムランのスレンドロと、2つ1組の楽器のうなり(オンバ)を、図と音で見る。

スレンドロは1オクターブに5音で、ジャワのものはほぼ等しい間隔(Wikipedia「Slendro」)。
ここでは、5つに等しく分けた形(1段 240セント)を、スレンドロの「型」として使う。実際の調律はガムランごとに違う。
楽団ごとの違いを示すために、AI(Claude)が作った例を2つ並べる(測った値ではない):
  楽団A: 0, 231, 474, 717, 955  楽団B: 0, 248, 486, 703, 949(セント)
うなり: バリのガムランは、2つ1組の楽器をわずかにずらして調律し、うなりを出す(Wikipedia「Gamelan」)。
金属の打楽器らしく、強く鳴ってから減衰する音で鳴らす(倍音は整数倍からずらしてある。金属の板の音のまね)。

ex01-スレンドロの図: 平均律の12音、5等分のスレンドロ、楽団A、楽団B を数直線に並べる
ex02-スレンドロの音: 5等分のスレンドロを上がって下がる → 楽団A → 楽団B。1音0.5秒、間に0.8秒の無音
ex03-オンバ: 1つの音 → 2つ1組を 0Hz ずらす(うなりなし)→ 3Hz → 6Hz ずらす。各4秒

使い方: python s1_5_gamelan.py <出力フォルダ>
"""
import subprocess
import sys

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
BASE = 293.66  # 始めの音(レ4 あたり。ガムランの高さを表すものではない)
EQ5 = [0, 240, 480, 720, 960]
A_ = [0, 231, 474, 717, 955]
B_ = [0, 248, 486, 703, 949]

fig, ax = plt.subplots(figsize=(13, 5))
rows = [("平均律(12音)", list(range(0, 1300, 100)), "#1f5fbf"), ("スレンドロの型(5等分)", EQ5 + [1200], "#e07b00"),
        ("楽団Aの例", A_ + [1200], "#2a8a3a"), ("楽団Bの例", B_ + [1200], "#7a3fbf")]
for i, (name, cs, col) in enumerate(rows):
    y = 3 - i
    for c in cs:
        ax.plot([c, c], [y - 0.3, y + 0.3], color=col, lw=2)
        if i:
            ax.text(c, y + 0.38, f"{c}", ha="center", fontsize=8, color=col)
    ax.text(-30, y, name, ha="right", va="center", fontsize=11, color=col)
ax.set_xlim(-330, 1250)
ax.set_ylim(-0.7, 3.8)
ax.set_yticks([])
ax.set_xlabel("始めの音からの高さ(セント)")
ax.set_title("スレンドロ: 1オクターブに5つの音。ほぼ等しい間隔だが、ガムランごとに少しずつ違う(楽団A・Bは AI が作った例)", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex01-スレンドロの図.png", dpi=120)

PARTIALS = [(1, 1.0), (2.76, 0.5), (5.40, 0.25)]  # 金属の板のような、整数倍でない倍音


def strike(f, sec, detune=0.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = np.zeros_like(t)
    for ff in ([f, f + detune] if detune else [f]):  # detune があれば、2つ1組の楽器としてずらした2音を鳴らす
        for r, a in PARTIALS:
            y += a * np.exp(-t * (1.2 + r * 0.6)) * np.sin(2 * np.pi * ff * r * t)
    return y * np.clip(t / 0.003, 0, 1)


def scale(cs):
    seq = cs + [1200] + cs[::-1]
    return np.concatenate([strike(BASE * 2 ** (c / 1200), 0.5) for c in seq])


gap = np.zeros(int(RATE * 0.8))
y = np.concatenate([scale(EQ5), gap, scale(A_), gap, scale(B_), gap])
wav = f"{out}/ex02-スレンドロの音.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

f0 = 440.0
single = strike(f0, 4.0)
pair0 = strike(f0, 4.0) * 2  # ずれ 0Hz の2つ1組は、同じ音を2倍の大きさで鳴らすのと同じ
pair3 = strike(f0 - 1.5, 4.0, detune=3.0)
pair6 = strike(f0 - 3.0, 4.0, detune=6.0)
parts = [single * 2, gap, pair0, gap, pair3, gap, pair6, gap]
y = np.concatenate(parts)
wav = f"{out}/ex03-オンバ.wav"
print(_save(wav, y / np.max(np.abs(y)), 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
