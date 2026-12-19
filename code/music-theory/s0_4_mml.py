"""段階0-4(#195): モチーフを MML(文字で音楽を書く言語)で書き、その文字列を読んで鳴らす。

MML の書き方は Wikipedia「Music Macro Language」(英語版)の説明による。
  c d e f g a b = 音の名前、+ か # = シャープ、- = フラット、後ろの数 = 長さ(8 なら8分音符)
  r = 休符、o = オクターブ、> < = 1オクターブ上げる・下げる、l = 数を書かないときの長さ、t = 速さ(1分の拍数)、v = 音量
方言(機種ごとの違い)があり、o の番号がどの高さに当たるかは機種で違う。ここでは o4 の c を真ん中のド(C4)とした。
音は矩形波(当時のパソコンの音源に近い、角ばった波)で合成した。特定の機種の音ではない。

ex05-MMLのモチーフ: #191 で完成にしたリズムのモチーフを、下の MML の文字列から鳴らした音(2回くり返す)

使い方: python s0_4_mml.py <出力フォルダ>
"""
import re
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
MML = "t100 o4 l8 r16 c16 r16 g16 f4 e r d f e r g c g r4 r"
STEPS = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def parse(mml):
    """MML の文字列を (秒, 周波数か None) の並びにする。"""
    tempo, octave, length, events = 120, 4, 4, []
    for cmd, acc, num in re.findall(r"([a-grotlv<>])([+#-]?)(\d*)", mml.replace(" ", "")):
        if cmd == "t":
            tempo = int(num)
        elif cmd == "o":
            octave = int(num)
        elif cmd == "l":
            length = int(num)
        elif cmd == ">":
            octave += 1
        elif cmd == "<":
            octave -= 1
        elif cmd in STEPS or cmd == "r":
            sec = 60 / tempo * 4 / int(num or length)  # 4分音符が1拍
            if cmd == "r":
                events.append((sec, None))
            else:
                semi = STEPS[cmd] + (1 if acc in "+#" and acc else -1 if acc == "-" else 0)
                midi = 12 * (octave + 1) + semi
                events.append((sec, 440 * 2 ** ((midi - 69) / 12)))
    return events


def square(f, sec):
    t = np.arange(int(RATE * sec)) / RATE
    y = np.sign(np.sin(2 * np.pi * f * t)) * 0.5
    fade = np.minimum(1, np.minimum(t / 0.005, (sec - t) / 0.01))  # 音の頭と終わりのプツッという音を消す
    return y * np.clip(fade, 0, 1)


events = parse(MML)
# 音と音の間に少しすき間を置く(長さの9割だけ鳴らす)
parts = []
for s, f in events:
    parts.append(square(f, s * 0.9) if f else np.zeros(int(RATE * s * 0.9)))
    parts.append(np.zeros(int(RATE * s * 0.1)))
y = np.concatenate(parts * 2 + [np.zeros(int(RATE * 0.5))])
wav = f"{out}/ex05-MMLのモチーフ.wav"
print(_save(wav, y, 0.3), MML, [(round(s, 3), round(f, 1) if f else None) for s, f in events])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
