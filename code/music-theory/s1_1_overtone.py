"""段階1-1(#196): 1つの低い音の中から、倍音を1つずつ強めてメロディーを作る(倍音唱法のまね)。

基音は ラ2(110Hz)。基音の 1〜16 倍の倍音を、上ほど弱くして足す(これが「1つの声」)。
倍音唱法では、口と喉の形で一部の倍音を強めて旋律にする。トゥバでは主に 6, 8, 9, 10, 12, 13 倍音を使う
(Wikipedia「Overtone singing」英語版)。ここでは、その倍音を順に強めて鳴らす。

ex01-倍音でメロディー: 次の3つを、間に0.5秒の無音を入れて順に鳴らす
  1. 倍音を強めない低い音だけ(3秒)
  2. 同じ低い音のまま、6→8→9→10→12→10→9→8→6 倍音を順に強める
  3. 2で強めた倍音だけを、正弦波で鳴らす(2の中に隠れていたメロディー)

使い方: python s1_1_overtone.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
F0 = 110.0
MELODY = [6, 8, 9, 10, 12, 10, 9, 8, 6]
STEP = 0.7


def drone(sec, boost=None):
    """boost は 各時点で強める倍音の番号の並び(サンプルごと)。None なら強めない。"""
    n = int(RATE * sec)
    t = np.arange(n) / RATE
    y = np.zeros(n)
    for k in range(1, 17):
        amp = 1 / k
        if boost is not None:
            amp = amp + 1.2 * (boost == k)  # 選んだ倍音だけを大きくする
        y += amp * np.sin(2 * np.pi * F0 * k * t)
    return y


def smooth(x, ms=30):
    w = int(RATE * ms / 1000)
    return np.convolve(x, np.ones(w) / w, mode="same")


def boosted(sec):
    n = int(RATE * sec)
    idx = np.minimum((np.arange(n) / RATE / STEP).astype(int), len(MELODY) - 1)
    ks = np.array(MELODY)[idx]
    t = np.arange(n) / RATE
    y = np.zeros(n)
    for k in range(1, 17):
        amp = 1 / k + 1.2 * smooth((ks == k).astype(float))  # 切り替えをなめらかにする
        y += amp * np.sin(2 * np.pi * F0 * k * t)
    return y, ks


def fade(x):
    i = np.arange(len(x))
    return x * np.clip(np.minimum(i / (RATE * 0.02), (len(x) - i) / (RATE * 0.05)), 0, 1)


sec = STEP * len(MELODY)
y2, ks = boosted(sec)
t = np.arange(len(ks)) / RATE
y3 = np.sin(2 * np.pi * np.cumsum(F0 * ks) / RATE)  # 位相をつなげて、切り替えのクリック音を消す
gap = np.zeros(int(RATE * 0.5))
parts = [drone(3.0), y2, y3 * 2.0]
parts = [fade(p / np.max(np.abs(p))) for p in parts]
y = np.concatenate([parts[0], gap, parts[1], gap, parts[2], gap])
wav = f"{out}/ex01-倍音でメロディー.wav"
print(_save(wav, y, 0.4))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
