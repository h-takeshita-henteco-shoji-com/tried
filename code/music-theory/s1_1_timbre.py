"""段階1-1(#196): 倍音の混ぜ方と音量の変化だけを変えて、同じ高さの音の音色を比べる。

高さはすべて ラ3(220Hz)、2秒ずつ。倍音は 20倍音まで。
  1. 正弦波: 倍音なし(基音だけ)
  2. 奇数倍音だけ: 1, 3, 5 … 倍音を大きさ 1/k で(矩形波に近い)。クラリネットは主に奇数倍音が強まる
  3. すべての倍音: 1, 2, 3 … 倍音を大きさ 1/k で(のこぎり波に近い)。弓で弾く弦は、のこぎり波に近い動きをする
  4. 3 と同じ倍音を、はじいた弦のように鳴らす: 立ち上がりを速くし、音を減衰させる。高い倍音ほど速く減衰させる
出典: Wikipedia「Clarinet」「Sawtooth wave」「Timbre」(英語版)。1〜3は楽器そのものの音ではなく、倍音の混ぜ方の違いを聴くための合成音。

ex09-倍音と音色: 1〜4を、間に0.6秒の無音を入れて順に鳴らす
ex10-倍音と音色の図: 1〜3の倍音の大きさを棒で並べる

使い方: python s1_1_timbre.py <出力フォルダ>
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
F0, SEC, TOP = 220.0, 2.0, 20
t = np.arange(int(RATE * SEC)) / RATE
RECIPES = [("1. 正弦波(倍音なし)", {1: 1.0}),
           ("2. 奇数倍音だけ(クラリネットに近い傾向)", {k: 1 / k for k in range(1, TOP + 1, 2)}),
           ("3. すべての倍音(弓で弾く弦に近い傾向)", {k: 1 / k for k in range(1, TOP + 1)})]


def tone(amps, plucked=False):
    y = np.zeros_like(t)
    for k, a in amps.items():
        env = np.exp(-t * (1.5 + 0.6 * k)) if plucked else 1.0  # 高い倍音ほど速く減衰
        y += a * env * np.sin(2 * np.pi * F0 * k * t)
    rise = 0.003 if plucked else 0.05
    y *= np.clip(np.minimum(t / rise, (SEC - t) / 0.05), 0, 1)
    return y / np.sqrt(np.mean(y[: int(RATE * 0.3)] ** 2))  # 鳴り始めの音量(実効値)をそろえる


parts = [tone(a) for _, a in RECIPES] + [tone(RECIPES[2][1], plucked=True)]
peak = max(np.max(np.abs(p)) for p in parts)
gap = np.zeros(int(RATE * 0.6))
y = np.concatenate(sum([[p / peak, gap] for p in parts], []))
wav = f"{out}/ex09-倍音と音色.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
for ax, (name, amps) in zip(axes, RECIPES):
    ks = list(range(1, TOP + 1))
    ax.bar(ks, [amps.get(k, 0) for k in ks], color="#1f5fbf")
    ax.set_title(name, loc="left", fontsize=12)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("大きさ")
axes[-1].set_xticks(range(1, TOP + 1))
axes[-1].set_xlabel("何倍音か(1 が基音)")
fig.suptitle("同じ高さ(220Hz)でも、倍音の混ぜ方で音色が変わる", fontsize=14)
fig.tight_layout()
png = f"{out}/ex10-倍音と音色の図.png"
fig.savefig(png, dpi=120)
print(png)
