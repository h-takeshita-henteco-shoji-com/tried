"""段階1-2(#197): 完全5度(3:2)を積み重ねて、ピタゴラス音律のドレミファソラシを作る。

ドを 261.63Hz(平均律のド4 と同じ)とする。
ドから上へ 3/2 を5回掛けると ソ レ ラ ミ シ、下へ1回(2/3を掛ける)と ファ が出る。
オクターブ(2倍)を掛けたり割ったりして、ド4〜ド5 の間にたたむ。
  ド 1  レ 9/8  ミ 81/64  ファ 4/3  ソ 3/2  ラ 27/16  シ 243/128  ド 2
全音(ド→レ など)は 9/8、半音(ミ→ファ、シ→ド)は 256/243。
平均律は 2^(n/12)(n は半音の数)。

ex02-5度を積み重ねる: 次の3つを、間に0.8秒の無音を入れて鳴らす(1音0.5秒)
  1. 5度の鎖: ファ3 ド4 ソ4 レ5 ラ5 ミ6 シ6 を低い順に(となりどうしが 3:2)
  2. ピタゴラス音律のドレミファソラシド(1オクターブにたたんだもの)
  3. 平均律のドレミファソラシド(比べるため)
ex03-5度を積み重ねる図: 上に5度の鎖、下に1オクターブにたたんだ音階と、平均律とのずれ(セント)

使い方: python s1_2_pythagorean_scale.py <出力フォルダ>
"""
import math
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
# 5度の鎖(ドから何回 3/2 を掛けたか)
CHAIN = [("ファ", -1), ("ド", 0), ("ソ", 1), ("レ", 2), ("ラ", 3), ("ミ", 4), ("シ", 5)]


def fold(r):
    while r >= 2:
        r /= 2
    while r < 1:
        r *= 2
    return r


SCALE = [("ド", Fr(1)), ("レ", Fr(9, 8)), ("ミ", Fr(81, 64)), ("ファ", Fr(4, 3)), ("ソ", Fr(3, 2)),
         ("ラ", Fr(27, 16)), ("シ", Fr(243, 128)), ("ド", Fr(2))]
ET_STEPS = [0, 2, 4, 5, 7, 9, 11, 12]
for (n, r), (_, k) in zip(sorted(SCALE[:-1]), []):
    pass
# 鎖から作った値と表が一致することを確かめる
for name, k in CHAIN:
    r = fold(Fr(3, 2) ** k)
    assert any(r == v for nm, v in SCALE if nm == name), (name, r)

chain_freqs = [C4 * float(Fr(3, 2) ** k) for _, k in CHAIN]
pyth = [C4 * float(r) for _, r in SCALE]
et = [C4 * 2 ** (n / 12) for n in ET_STEPS]
notes = [(f, 0.5) for f in chain_freqs] + [([], 0.8)] + [(f, 0.5) for f in pyth] + [([], 0.8)] + [(f, 0.5) for f in et] + [([], 0.5)]
wav = write_wav(f"{out}/ex02-5度を積み重ねる.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print(wav)

cents = lambda r: 1200 * math.log2(r)
fig, axes = plt.subplots(2, 1, figsize=(12, 8.5), gridspec_kw={"height_ratios": [1, 1.2]})
ax = axes[0]
for i, ((name, k), f) in enumerate(zip(CHAIN, chain_freqs)):
    ax.plot(i, f, "o", color="#1f5fbf", ms=12)
    ax.text(i, f * 1.12, f"{name}\n{f:.0f}Hz", ha="center", fontsize=11)
    if i:
        ax.annotate("", xy=(i - 0.08, f / 1.02), xytext=(i - 0.92, chain_freqs[i - 1] * 1.02),
                    arrowprops=dict(arrowstyle="->", color="#e07b00", lw=1.5))
        ax.text(i - 0.5, (f * chain_freqs[i - 1]) ** 0.5 / 1.25, "×3/2", ha="center", fontsize=10, color="#e07b00")
ax.set_yscale("log")
ax.set_ylim(100, 2600)
ax.set_yticks([125, 250, 500, 1000, 2000], ["125", "250", "500", "1000", "2000"])
ax.minorticks_off()
ax.set_xlim(-0.6, 6.6)
ax.set_xticks([])
ax.set_ylabel("周波数(Hz、対数の目盛り)")
ax.set_title("1. 5度の鎖: となりの音は、周波数がちょうど 3/2 倍", loc="left", fontsize=13)

ax = axes[1]
for i, (name, r) in enumerate(SCALE):
    c = cents(float(r))
    d = c - ET_STEPS[i] * 100
    ax.bar(i, c, color="#1f5fbf", width=0.6)
    ax.text(i, c + 40, f"{name}\n{r.numerator}/{r.denominator}" if r.denominator > 1 else f"{name}\n{r.numerator}", ha="center", fontsize=11)
    ax.text(i, -170, f"{d:+.1f}", ha="center", fontsize=11, color="#d00000")
for i in range(7):
    step = SCALE[i + 1][1] / SCALE[i][1]
    lab = "9/8" if step == Fr(9, 8) else "256/243"
    ax.text(i + 0.5, cents(float(SCALE[i][1])) + 260, lab, ha="center", fontsize=9, color="#e07b00")
ax.text(-0.6, -170, "平均律との\nずれ(セント)", ha="right", va="center", fontsize=10, color="#d00000")
ax.set_ylim(-260, 1500)
ax.set_xlim(-1.4, 7.5)
ax.set_xticks([])
ax.set_ylabel("ドからの高さ(セント)")
ax.set_title("2. 1オクターブにたたんだ音階(橙はとなりの音との比: 全音 9/8、半音 256/243)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex03-5度を積み重ねる図.png", dpi=120)
print("ok")
