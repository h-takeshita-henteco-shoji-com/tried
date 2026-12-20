"""段階1-1(#196): 周波数の比が簡単な2つの音と、複雑な2つの音を同時に鳴らして比べる。

下の音は ラ3(220Hz)。上の音は、下の音に比を掛けた周波数(純正の比。平均律ではない)。
音は tone.py の合成音(基音と2〜6倍音)。比が簡単な順に並べる。
  1. 1オクターブ 2:1  2. 完全5度 3:2  3. 長3度 5:4  4. 増4度 45:32  5. 短2度 16:15

ex05-協和の聴き比べ: 1〜5を2秒ずつ、間に0.6秒の無音を入れて鳴らす
ex06-倍音の重なり: 1〜5の2つの音の倍音を縦線で並べ、重なる倍音に印を付ける

使い方: python s1_1_consonance.py <出力フォルダ>
"""
import subprocess
import sys
from fractions import Fraction

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from tone import write_wav

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BASE = 220.0
PAIRS = [("1オクターブ", Fraction(2, 1)), ("完全5度", Fraction(3, 2)), ("長3度", Fraction(5, 4)),
         ("増4度", Fraction(45, 32)), ("短2度", Fraction(16, 15))]
BLUE, ORANGE, RED = "#1f5fbf", "#e07b00", "#d00000"

notes = []
for _, r in PAIRS:
    notes += [([BASE, BASE * float(r)], 2.0), ([], 0.6)]
wav = write_wav(f"{out}/ex05-協和の聴き比べ.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print(wav)

TOP = 2000  # 図に描く周波数の上限(Hz)
fig, axes = plt.subplots(len(PAIRS), 1, figsize=(11, 9), sharex=True)
for ax, (name, r) in zip(axes, PAIRS):
    low = [BASE * k for k in range(1, 20) if BASE * k <= TOP]
    high = [BASE * float(r) * k for k in range(1, 20) if BASE * float(r) * k <= TOP]
    same = [f for f in low if any(abs(f - g) < 0.5 for g in high)]
    ax.vlines(low, 0, 1, color=BLUE, lw=2, label="下の音(220Hz)の倍音")
    ax.vlines(high, -1, 0, color=ORANGE, lw=2, label="上の音の倍音")
    for f in same:
        ax.plot(f, 0, "o", color=RED, ms=10)
    ax.axhline(0, color="gray", lw=0.5)
    ax.set_ylim(-1.3, 1.3)
    ax.set_yticks([])
    ax.set_title(f"{name}　比 {r.numerator}:{r.denominator}　重なる倍音 {len(same)}個(2000Hzまで)", fontsize=12, loc="left")
axes[0].plot([], [], "o", color=RED, label="重なる倍音")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.955), fontsize=10, ncol=3, frameon=False)
axes[-1].set_xlabel("周波数(Hz)")
fig.suptitle("比が簡単な2つの音ほど、倍音が多く重なる", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.93))
png = f"{out}/ex06-倍音の重なり.png"
fig.savefig(png, dpi=120)
print(png)
