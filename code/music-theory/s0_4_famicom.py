"""段階0-4(#195): ファミコンの音の制約(矩形波2つ、三角波1つ、ノイズ1つ)で、モチーフと和音を鳴らす。

音源の作りは Wikipedia「Ricoh 2A03」(英語版)による。録音した音を鳴らす DPCM は、ほとんどのゲームが使わなかったので使わない。
メロディーと和音は、この回で決めた案A(ソ レ ド シ ラ ド シ レ に G C | D7 G)。
  矩形波1: メロディー(波の形は 25%)
  矩形波2: 和音。和音を全部同時には鳴らせないので、和音の音を16分音符で順に鳴らす(アルペジオ)。波の形は 12.5%
  三角波: ベース(和音の根音)。音量は変えられないので一定。波は16段の階段にして、本物の段々の形をまねる
  ノイズ: ドラムの代わり。短い音を8分音符ごと、2拍目と4拍目は長めの音
各チャンネルの音量の比率と、アルペジオで鳴らす音の順番はAIが決めた。実機の音を録音したものではなく、特定の機械をまねた合成音。

ex06-ファミコンの制約のモチーフ: 1分に120拍で2回くり返す

使い方: python s0_4_famicom.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import note

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BPM = 120
BEAT = 60 / BPM
MELODY = ["G4", "D5", "C5", "B4", "A4", "C5", "B4", "D5"]
CHORDS = [("G", 0), ("C", 2), ("D7", 4), ("G", 6)]
ARP = {"G": ["G4", "B4", "D5"], "C": ["G4", "C5", "E5"], "D7": ["F#4", "A4", "C5", "D5"]}
ROOT = {"G": "G2", "C": "C3", "D7": "D3"}
freq = lambda n: note.Note(n).pitch.frequency


def pulse(f, sec, duty, gain):
    t = np.arange(int(RATE * sec)) / RATE
    y = np.where((t * f) % 1 < duty, 1.0, -1.0)
    return y * gain * np.clip(np.minimum(t / 0.003, (sec - t) / 0.01), 0, 1)


def triangle(f, sec, gain):
    t = np.arange(int(RATE * sec)) / RATE
    tri = 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
    stepped = np.round((tri + 1) / 2 * 15) / 15 * 2 - 1  # 16段の階段
    return stepped * gain * np.clip(np.minimum(t / 0.003, (sec - t) / 0.01), 0, 1)


rng = np.random.default_rng(3)


def noise(sec, gain, decay):
    t = np.arange(int(RATE * sec)) / RATE
    return np.sign(rng.standard_normal(len(t))) * gain * np.exp(-t * decay)  # 1ビットの雑音に近い音


bars = 2
total = bars * 4
y = np.zeros(int((total * 2 * BEAT + 1) * RATE))


def add(x, beat):
    j = int(beat * BEAT * RATE)
    y[j:j + len(x)] += x[:len(y) - j]


for loop in range(2):
    base = loop * total
    for i, n in enumerate(MELODY):
        add(pulse(freq(n), BEAT * 0.9, 0.25, 0.22), base + i)
    for c, at in CHORDS:
        tones = ARP[c]
        for k in range(8):  # 2拍を16分音符8つで
            add(pulse(freq(tones[k % len(tones)]), BEAT / 4 * 0.9, 0.125, 0.10), base + at + k / 4)
        add(triangle(freq(ROOT[c]), BEAT * 2 * 0.95, 0.35), base + at)
    for e in range(total * 2):
        b = e / 2
        if e % 4 == 2:  # 2拍目と4拍目
            add(noise(0.18, 0.18, 14), base + b)
        else:
            add(noise(0.04, 0.08, 60), base + b)
wav = f"{out}/ex06-ファミコンの制約のモチーフ.wav"
print(_save(wav, y, 0.5))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
