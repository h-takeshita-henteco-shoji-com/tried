"""段階1-1(#196): 加算合成(正弦波を足す方法)だけで、ピアノ・フルート・バイオリンらしいド4 を作る。

高さはすべて ド4(261.63Hz)。どれも録音は使わず、倍音の大きさと時間変化を指定して足す。値はすべて AI(Claude)が決めたもの。
  フルートらしい音: 基音が強く、高い倍音は急に弱くなる(UNSW「Flute acoustics」の、弱く吹くと基音が強いという説明による)。
      立ち上がりは 80ミリ秒。揺れ(ビブラート)は 5Hz、±8セント。息の音として、弱い雑音を混ぜる
  バイオリンらしい音: すべての倍音を 1/k で(弓で弾く弦の動き)。胴の響きをまねて、450Hz 付近と 2〜3kHz 付近の倍音を強める
      (Wikipedia「Violin acoustics」の、胴の主な共鳴 392〜494Hz と、良い楽器が 2〜3kHz でよく振動するという説明による)。
      立ち上がりは 60ミリ秒。0.3秒後から揺れ 6Hz、±15セント。弓がこすれる音として、弱い雑音を混ぜる
  ピアノらしい音: 立ち上がり 2ミリ秒で、そのあと減衰する。高い倍音ほど速く減衰させる。
      倍音は硬い弦の式 f_n = n·F0·√(1+B·n²) でずらす(B=0.0004 は AI が決めた値で、実際のピアノを測った値ではない)。
      1音に2本の弦があるとして、0.6セントずらした2つの音を重ねる。ハンマーが当たる音として、短い雑音を混ぜる

ex15-加算合成で楽器らしいド: フルート → バイオリン → ピアノ の順に2.5秒ずつ、間に0.6秒の無音
ex16-加算合成の音の倍音: 3つの音の、時間と周波数の図(スペクトログラム)

使い方: python s1_1_instruments.py <出力フォルダ>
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
F0, SEC = 261.63, 2.5
t = np.arange(int(RATE * SEC)) / RATE
rng = np.random.default_rng(7)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / RATE)
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = (1 - a) * x[i] + a * y[i - 1]
    return y


def bandnoise(lo, hi):
    n = rng.standard_normal(len(t))
    return lowpass(n, hi) - lowpass(n, lo)


def vibrato_phase(rate, cents, delay=0.0):
    depth = np.clip((t - delay) / 0.4, 0, 1) * cents
    ratio = 2 ** (depth * np.sin(2 * np.pi * rate * t) / 1200)
    return np.cumsum(ratio) / RATE  # 位相に使う「時間」


def sustain_env(attack, release=0.15):
    return np.clip(np.minimum(t / attack, (SEC - t) / release), 0, 1)


def flute():
    tt = vibrato_phase(5, 8)
    amps = [1, 0.3, 0.12, 0.05, 0.025, 0.012]
    y = sum(a * np.sin(2 * np.pi * F0 * k * tt) for k, a in enumerate(amps, 1))
    y += 0.04 * bandnoise(800, 4000) / 0.3  # 息の音
    return y * sustain_env(0.08)


def violin():
    tt = vibrato_phase(6, 15, delay=0.3)
    y = np.zeros_like(t)
    for k in range(1, 40):
        f = F0 * k
        if f > 9000:
            break
        body = 1 + 1.5 * np.exp(-((f - 450) / 120) ** 2) + 2.0 * np.exp(-((f - 2500) / 600) ** 2)
        y += body / k * np.sin(2 * np.pi * f * tt)
    y += 0.05 * bandnoise(1500, 6000) / 0.3  # 弓がこすれる音
    return y * sustain_env(0.06)


def piano():
    B = 0.0004
    y = np.zeros_like(t)
    for detune in (0.0, 0.6):  # 2本の弦
        f1 = F0 * 2 ** (detune / 1200)
        for k in range(1, 25):
            f = k * f1 * np.sqrt(1 + B * k ** 2) / np.sqrt(1 + B)
            if f > 9000:
                break
            amp = 1 / k ** 1.1
            env = 0.6 * np.exp(-t * (2.5 + 0.9 * k)) + 0.4 * np.exp(-t * (0.5 + 0.15 * k))  # 速い減衰と長い余韻
            y += amp * env * np.sin(2 * np.pi * f * t)
    thump = bandnoise(50, 1500) * np.exp(-t * 60) * 0.6  # ハンマーの音
    y += thump / 0.3
    return y * np.clip(np.minimum(t / 0.002, (SEC - t) / 0.2), 0, 1)


names = ["フルートらしい音", "バイオリンらしい音", "ピアノらしい音"]
parts = [flute(), violin(), piano()]
parts = [p / np.sqrt(np.mean(p[: int(RATE * 0.5)] ** 2)) for p in parts]  # 最初の0.5秒の音量をそろえる
peak = max(np.max(np.abs(p)) for p in parts)
gap = np.zeros(int(RATE * 0.6))
y = np.concatenate(sum([[p / peak, gap] for p in parts], []))
wav = f"{out}/ex15-加算合成で楽器らしいド.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

fig, axes = plt.subplots(1, 3, figsize=(13, 4.8), sharey=True)
for ax, name, p in zip(axes, names, parts):
    ax.specgram(p, NFFT=4096, Fs=RATE, noverlap=3584, cmap="magma", vmin=-80)
    ax.set_ylim(0, 4000)
    ax.set_title(name, fontsize=12)
    ax.set_xlabel("時間(秒)")
axes[0].set_ylabel("周波数(Hz)")
fig.suptitle("横線の1本1本が倍音。明るいほど強い(加算合成で作った ド4)", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(f"{out}/ex16-加算合成の音の倍音.png", dpi=120)
print("ok")
