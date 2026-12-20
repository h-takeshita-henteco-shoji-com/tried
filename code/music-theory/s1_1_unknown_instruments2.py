"""段階1-1(#196): 特徴を大きく変えた3つの架空の楽器を作り、ドレミファソラシドを鳴らす。

倍音の周波数・大きさ・時間変化は、すべて AI(Claude)が決めた値。実在の楽器をまねたものではない。
  普通の楽器(基準): 整数倍の倍音、大きさ 1/k、はじいたように減衰
  架空1「金属の鐘」: 倍音を整数倍にしない。基音の 1, 2.76, 5.40, 8.93, 13.34 倍に置き、どれも強めにする。打って長く響く
  架空2「あとから光る笛」: 奇数倍音だけ(1, 3, 5 … 15)。高い倍音ほど遅れて大きくなる。
      鳴り始めは少し低い音から 0.15秒で上がり、深い揺れ(7Hz、±40セント)をかける
  架空3「広げた倍音の弦」: k倍音を基音の k^S 倍(2倍音が 2.25倍)にし、高い倍音も強めにする(大きさ 1/k^0.4)。
      倍音ごとに 3Hz ずらした音を重ね、きらきらしたうなりを出す。はじいたように減衰
  架空3 には、1オクターブを 2.25倍に広げた音階で鳴らす版も付ける(倍音が重なる音程に合わせた音階)

ex22-3つの架空の楽器でドレミ: 普通 → 架空1 → 架空2 → 架空3 → 架空3(広げた音階)の順。
  各組は ド4 からドレミファソラシドを1音0.45秒、最後に下のドと上のドを同時に1.8秒。組の間に0.8秒の無音
ex23-3つの架空の楽器のスペクトログラム: 4つの楽器で ド4 を2.5秒鳴らしたときのスペクトログラム

使い方: python s1_1_unknown_instruments2.py <出力フォルダ>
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
C4 = 261.63
STEPS = [0, 2, 4, 5, 7, 9, 11, 12]
S3 = math.log2(2.25)


def tt(sec):
    return np.arange(int(RATE * sec)) / RATE


def edge(t, sec, attack, release=0.05):
    return np.clip(np.minimum(t / attack, (sec - t) / release), 0, 1)


def normal(f0, sec):
    t = tt(sec)
    y = sum(np.exp(-t * (1.0 + 0.3 * k)) / k * np.sin(2 * np.pi * f0 * k * t) for k in range(1, 13) if f0 * k < 12000)
    return y * edge(t, sec, 0.005)


def bell(f0, sec):
    t = tt(sec)
    ratios = [1, 2.76, 5.40, 8.93, 13.34]
    amps = [1, 0.9, 0.7, 0.5, 0.35]
    y = sum(a * np.exp(-t * (0.6 + 0.25 * i)) * np.sin(2 * np.pi * f0 * r * t) for i, (r, a) in enumerate(zip(ratios, amps)) if f0 * r < 12000)
    return y * edge(t, sec, 0.002)


def glow_flute(f0, sec):
    t = tt(sec)
    glide = 2 ** (-0.3 * np.exp(-t / 0.05) / 12 * 5)  # 少し低い所から上がる
    vib = 2 ** (40 * np.sin(2 * np.pi * 7 * t) * np.clip((t - 0.1) / 0.3, 0, 1) / 1200)
    phase_t = np.cumsum(glide * vib) / RATE
    y = np.zeros_like(t)
    for k in range(1, 16, 2):
        if f0 * k > 12000:
            break
        grow = 1 - np.exp(-t / (0.03 + 0.08 * k))  # 高い倍音ほど遅れて大きくなる
        y += grow / k ** 0.5 * np.sin(2 * np.pi * f0 * k * phase_t)
    return y * edge(t, sec, 0.06, 0.1)


def stretched_string(f0, sec):
    t = tt(sec)
    y = np.zeros_like(t)
    for k in range(1, 13):
        f = f0 * k ** S3
        if f > 12000:
            break
        env = np.exp(-t * (0.9 + 0.15 * k)) / k ** 0.4
        y += env * (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * (f + 3) * t))
    return y * edge(t, sec, 0.003)


INST = [("普通の楽器(基準)", normal, 2.0), ("架空1 金属の鐘", bell, 2.0), ("架空2 あとから光る笛", glow_flute, 2.0),
        ("架空3 広げた倍音の弦", stretched_string, 2.0), ("架空3 広げた倍音の弦(広げた音階)", stretched_string, 2.25)]


def rms_norm(x):
    return x / np.sqrt(np.mean(x ** 2))


def scale(fn, octave):
    fs = [C4 * octave ** (s / 12) for s in STEPS]
    y = np.concatenate([rms_norm(fn(f, 0.45)) for f in fs])
    both = rms_norm(fn(fs[0], 1.8) + fn(fs[-1], 1.8))
    return np.concatenate([y, np.zeros(int(RATE * 0.2)), both])


parts = [scale(fn, octv) for _, fn, octv in INST]
peak = max(np.max(np.abs(p)) for p in parts)
gap = np.zeros(int(RATE * 0.8))
y = np.concatenate(sum([[p / peak, gap] for p in parts], []))
wav = f"{out}/ex22-3つの架空の楽器でドレミ.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

fig, axes = plt.subplots(1, 4, figsize=(15, 5), sharey=True)
for ax, (name, fn, _) in zip(axes, INST[:4]):
    x = fn(C4, 2.5)
    x = x / np.max(np.abs(x)) + 1e-6 * np.random.default_rng(0).standard_normal(len(x))
    ax.specgram(x, NFFT=4096, Fs=RATE, noverlap=3584, cmap="magma", vmin=-90)
    ax.set_ylim(0, 5000)
    ax.set_title(name, fontsize=12)
    ax.set_xlabel("時間(秒)")
axes[0].set_ylabel("周波数(Hz)")
fig.suptitle("4つの楽器で ド4(261.63Hz)を鳴らしたときのスペクトログラム(横線が倍音、明るいほど強い)", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(f"{out}/ex23-3つの架空の楽器のスペクトログラム.png", dpi=120)
print("ok")
