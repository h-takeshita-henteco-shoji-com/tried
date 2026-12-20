"""段階1-1(#196): 倍音を整数倍から広げた「架空の楽器」を作り、協和する音程が変わるかを聴く。

架空の楽器の k倍音は、f0 × k^S(S = log2(2.1) ≈ 1.07)。2倍音が基音のちょうど 2.1倍になる。
4倍音は 2.1² 倍、8倍音は 2.1³ 倍で、「広げた1オクターブ」2.1:1 の上で倍音が重なる並び。
倍音の並びに合わせて協和する音程が変わる、という Sethares『Tuning, Timbre, Spectrum, Scale』の考え方を確かめる。
比べるための普通の楽器は、k倍音が f0 × k(整数倍)。倍音の大きさと時間変化は、2つの楽器で同じにした。

ex19-架空の楽器: 次の5つを2.2秒ずつ、間に0.6秒の無音を入れて鳴らす(下の音は 220Hz)
  1. 架空の楽器の1音
  2. 架空の楽器で 2:1(普通の1オクターブ)
  3. 架空の楽器で 2.1:1(広げた1オクターブ)
  4. 普通の楽器で 2:1
  5. 普通の楽器で 2.1:1
ex20-架空の楽器の倍音の重なり: 2〜5の倍音を ex06 と同じ形で並べる

使い方: python s1_1_unknown_instrument.py <出力フォルダ>
"""
import math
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
BASE, SEC, K = 220.0, 2.2, 10
S = math.log2(2.1)
t = np.arange(int(RATE * SEC)) / RATE


def partials(f0, stretched):
    return [f0 * (k ** S if stretched else k) for k in range(1, K + 1)]


def note(f0, stretched):
    y = np.zeros_like(t)
    for k, f in enumerate(partials(f0, stretched), 1):
        y += np.exp(-t * (0.8 + 0.25 * k)) / k ** 0.8 * np.sin(2 * np.pi * f * t)
    return y * np.clip(np.minimum(t / 0.005, (SEC - t) / 0.1), 0, 1)


CASES = [("1. 架空の楽器の1音", [BASE], True),
         ("2. 架空の楽器 2:1(普通の1オクターブ)", [BASE, BASE * 2], True),
         ("3. 架空の楽器 2.1:1(広げた1オクターブ)", [BASE, BASE * 2.1], True),
         ("4. 普通の楽器 2:1", [BASE, BASE * 2], False),
         ("5. 普通の楽器 2.1:1", [BASE, BASE * 2.1], False)]
parts = [sum(note(f, st) for f in fs) for _, fs, st in CASES]
peak = max(np.max(np.abs(p)) for p in parts)
gap = np.zeros(int(RATE * 0.6))
y = np.concatenate(sum([[p / peak, gap] for p in parts], []))
wav = f"{out}/ex19-架空の楽器.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

BLUE, ORANGE, RED = "#1f5fbf", "#e07b00", "#d00000"
TOP = 2600
fig, axes = plt.subplots(4, 1, figsize=(11, 8.5), sharex=True)
for ax, (name, fs, st) in zip(axes, CASES[1:]):
    low = [f for f in partials(fs[0], st) if f <= TOP]
    high = [f for f in partials(fs[1], st) if f <= TOP]
    same = [f for f in low if any(abs(f - g) < 3 for g in high)]
    ax.vlines(low, 0, 1, color=BLUE, lw=2, label="下の音の倍音")
    ax.vlines(high, -1, 0, color=ORANGE, lw=2, label="上の音の倍音")
    for f in same:
        ax.plot(f, 0, "o", color=RED, ms=10)
    ax.axhline(0, color="gray", lw=0.5)
    ax.set_ylim(-1.3, 1.3)
    ax.set_yticks([])
    ax.set_title(f"{name[3:]}　重なる倍音 {len(same)}個({TOP}Hzまで)", fontsize=12, loc="left")
axes[0].plot([], [], "o", color=RED, label="重なる倍音")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.95), fontsize=10, ncol=3, frameon=False)
axes[-1].set_xlabel("周波数(Hz)")
fig.suptitle("架空の楽器では、広げた1オクターブ(2.1:1)で倍音が重なる", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(f"{out}/ex20-架空の楽器の倍音の重なり.png", dpi=120)
print("ok")
