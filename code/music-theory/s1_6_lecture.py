"""段階1-6(#271)の座学: 純正律、中全音律、ウェル・テンペラメント(ヴェルクマイスター第3)、12平均律。

鍵盤の12の音を、ドを基準にして各音律で調律する(セント。ド ＝ 0)。
- 純正律: ドを主音にした5リミットの比(ド♯ 16/15、レ 9/8、ミ♭ 6/5、ミ 5/4、ファ 4/3、ファ♯ 45/32、ソ 3/2、ラ♭ 8/5、ラ 5/3、シ♭ 9/5、シ 15/8)
- ピタゴラス音律: ミ♭ から ソ♯ まで、純正な5度(3:2)を11回積む
- 中全音律(4分の1コンマ): ミ♭ から ソ♯ まで、5度を 4分の1シントニック・コンマ狭めて積む(5度 ＝ 696.58セント)。ソ♯–ミ♭ がウルフの5度
- ヴェルクマイスター第3: Wikipedia「Werckmeister temperament」英語版の値
- 12平均律: 100セントごと

ex01-12の5度: 5度の圏の順(ド–ソ、ソ–レ、…、ファ–ド)に、12の5度が純正な5度(702)からどれだけずれるか
ex02-12の長3度: 12の音それぞれを根音にした長3度(半音4つ上)が、純正な長3度(386)からどれだけずれるか
ex03-ドミソを4つの音律で: ド・ミ・ソ の和音を、純正律 → 中全音律 → ヴェルクマイスター第3 → 12平均律 の順に
ex04-前奏曲の冒頭を2つの調で: バッハ「平均律クラヴィーア曲集」第1巻 前奏曲 ハ長調の1〜4小節を、
  ハ長調の中全音律 → 嬰ヘ長調(半音6つ上)の中全音律 → 嬰ヘ長調のヴェルクマイスター第3 → 嬰ヘ長調の12平均律 の順に。
  鍵盤の調律はドを基準のまま変えない(調だけを移す)
使い方: python s1_6_lecture.py <出力フォルダ>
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
C4 = 261.63
NAME = ["ド", "ド♯", "レ", "ミ♭", "ミ", "ファ", "ファ♯", "ソ", "ソ♯", "ラ", "シ♭", "シ"]


def c(r):
    return 1200 * np.log2(r)


def chain(fifth):
    """ミ♭(5度で3つ下)から ソ♯(8つ上)まで、同じ大きさの5度を積んだ12音(ドからのセント)。"""
    t = [0.0] * 12
    for k in range(-3, 9):
        t[(7 * k) % 12] = (k * fifth) % 1200
    return t


SC = 81 / 80
TUNINGS = {
    "純正律(ドが主音)": [0, c(16 / 15), c(9 / 8), c(6 / 5), c(5 / 4), c(4 / 3), c(45 / 32), c(3 / 2), c(8 / 5), c(5 / 3), c(9 / 5), c(15 / 8)],
    "ピタゴラス音律": chain(c(3 / 2)),
    "中全音律(4分の1コンマ)": chain(c(3 / 2) - c(SC) / 4),
    "ヴェルクマイスター第3": [0, 90.225, 192.180, 294.135, 390.225, 498.045, 588.270, 696.090, 792.180, 888.270, 996.090, 1092.180],
    "12平均律": [100.0 * k for k in range(12)],
}


def interval(t, a, semis):
    """音 a から半音 semis 個上の音までのセント(オクターブをまたぐときは 1200 を足す)。"""
    b = (a + semis) % 12
    return t[b] - t[a] + (1200 if a + semis >= 12 else 0)


FIFTHS = [(7 * k) % 12 for k in range(12)]  # ド ソ レ ラ ミ シ ファ♯ ド♯ ソ♯ ミ♭ シ♭ ファ
COL = {"純正律(ドが主音)": "#888888", "ピタゴラス音律": "#c77c00", "中全音律(4分の1コンマ)": "#d00000",
       "ヴェルクマイスター第3": "#2a9d4b", "12平均律": "#4a7fd6"}

for fname, semis, ref, title, ylim in [
    ("ex01-12の5度", 7, c(3 / 2), "12の5度が、純正な5度(3:2 ＝ 702セント)からどれだけずれるか", (-35, 45)),
    ("ex02-12の長3度", 4, c(5 / 4), "12の音を根音にした長3度が、純正な長3度(5:4 ＝ 386セント)からどれだけずれるか", (-45, 45)),
]:
    fig, axes = plt.subplots(len(TUNINGS), 1, figsize=(11, 10), sharex=True)
    for ax, (name, t) in zip(axes, TUNINGS.items()):
        dev = [interval(t, a, semis) - ref for a in FIFTHS]
        bars = ax.bar(range(12), dev, color=COL[name])
        for k, d in enumerate(dev):
            ax.text(k, d + (2 if d >= 0 else -2), "0" if abs(d) < 0.5 else f"{d:+.0f}", ha="center", va="bottom" if d >= 0 else "top", fontsize=8)
        ax.axhline(0, color="#333", lw=0.8)
        ax.set_ylim(*ylim)
        ax.set_ylabel("セント", fontsize=8)
        ax.set_title(name, loc="left", fontsize=11)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    labels = [f"{NAME[a]}–{NAME[(a + semis) % 12]}" for a in FIFTHS]
    axes[-1].set_xticks(range(12))
    axes[-1].set_xticklabels(labels, fontsize=9)
    fig.suptitle(title, fontsize=12)
    fig.text(0.5, 0.005, "0 ＝ 純正。棒が長いほど、うなりが速く、濁って聞こえる。鍵盤はドを基準に調律し、ド♯/レ♭ などは1つの鍵盤として扱う",
             ha="center", fontsize=9.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    fig.savefig(f"{out}/{fname}.png", dpi=120)
    plt.close(fig)


# ---- 音 ----
def tone(cents, sec, amp=0.5, decay=None):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (cents / 1200)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.35), (4, 0.2), (5, 0.1)])
    env = np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.1)
    if decay:
        env = env * np.exp(-t / decay)
    return amp * y * env


def pitch(t, semi):
    """C4 からの半音の数 → 調律表 t でのセント。"""
    o, pc = divmod(semi, 12)
    return t[pc] + 1200 * o


gap = np.zeros(int(RATE * 0.6))
order = ["純正律(ドが主音)", "中全音律(4分の1コンマ)", "ヴェルクマイスター第3", "12平均律"]
y = []
for name in order:
    t = TUNINGS[name]
    y += [sum(tone(pitch(t, s), 3.0, 0.4) for s in (0, 4, 7)), gap]
w = f"{out}/ex03-ドミソを4つの音律で.wav"
_save(w, np.concatenate(y), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# 前奏曲の1〜4小節(1小節 ＝ 16分音符16個。型は [0 1 2 3 4 2 3 4] を2回)
BARS = [[0, 4, 7, 12, 16], [0, 2, 9, 14, 17], [-1, 2, 7, 14, 17], [0, 4, 7, 12, 16]]
S16 = 0.16


def prelude(t, shift):
    n = int(RATE * (len(BARS) * 16 * S16 + 2.0))
    y = np.zeros(n)
    for b, notes in enumerate(BARS):
        for half in range(2):
            for k, idx in enumerate([0, 1, 2, 3, 4, 2, 3, 4]):
                start = int(RATE * ((b * 16 + half * 8 + k) * S16))
                x = tone(pitch(t, notes[idx] + shift), 1.6, 0.35, decay=0.7)
                y[start:start + len(x)] += x[: n - start]
    return y


y = []
for name, shift in [("中全音律(4分の1コンマ)", 0), ("中全音律(4分の1コンマ)", 6), ("ヴェルクマイスター第3", 6), ("12平均律", 6)]:
    y += [prelude(TUNINGS[name], shift), gap]
w = f"{out}/ex04-前奏曲の冒頭を2つの調で.wav"
_save(w, np.concatenate(y), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

for name, t in TUNINGS.items():
    print(name, [round(x, 1) for x in t])
print("ok")
