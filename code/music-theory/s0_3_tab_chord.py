"""段階0-3(#192): モチーフを、ギターのタブ譜と、コード譜(メロディーの上にコードネームを書いた楽譜)で書く。

モチーフは縦譜と同じ「ソ レ ド シ ラ ド シ レ」。ギターで弾きやすいよう、縦譜の図より1オクターブ低くした(G3〜D4)。
ギターの調弦は低い6弦から E2 A2 D3 G3 B3 E4(Wikipedia「ギター」の周波数 82.41〜329.63Hz による)。
タブ譜の決まり(線は弦で、いちばん上が1弦。数字はフレットの位置で、0は開放弦)は Wikipedia「タブラチュア」による。
  ソ=3弦0  レ=2弦3  ド=2弦1  シ=2弦0  ラ=3弦2
コード譜のコードネームは、AIが付けた案。2拍ずつ G C | D7 G。
  G=ソ シ レ  C=ド ミ ソ  D7=レ ファ# ラ ド(根音に短7度を足した和音。Wikipedia「和音」のC7の説明による)

ex04-モチーフ-タブ譜: 五線譜とタブ譜を上下に並べた図
ex05-モチーフ-コード譜: メロディーの上にコードネームを書いた楽譜。音は、メロディーと、和音を低く鳴らした伴奏

使い方: python s0_3_tab_chord.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import clef, harmony, meter, note, stream
from PIL import Image, ImageDraw, ImageFont

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"

# (音, 弦, フレット)
MOTIF = [("G3", 3, 0), ("D4", 2, 3), ("C4", 2, 1), ("B3", 2, 0),
         ("A3", 3, 2), ("C4", 2, 1), ("B3", 2, 0), ("D4", 2, 3)]
STRINGS = ["1弦 ミ", "2弦 シ", "3弦 ソ", "4弦 レ", "5弦 ラ", "6弦 ミ"]

# --- タブ譜 ---
p = stream.Part()
p.append(clef.Treble8vbClef())  # ギターの楽譜は、ト音記号の下に8を付けて1オクターブ低く読む
p.append(meter.TimeSignature("4/4"))
for n, _, _ in MOTIF:
    p.append(note.Note(n, quarterLength=1))
base = f"{out}/ex04-モチーフ-ギター五線譜"
export(p.makeNotation(), base, title="")
staff = Image.open(base + "-1.png").convert("RGB")

# タブ譜の数字を五線譜の音符の真下に置く。位置は MuseScore が書き出した画像から測った値(画像の左端からの画素)
NOTE_X = [120, 265, 415, 565, 740, 885, 1035, 1185]
BAR_X, END_X, LINE_START = 717, 1345, 100
pad, gap, top = 220, 46, 90
W = staff.width + pad
tab_h = top + gap * 5 + 60
tab = Image.new("RGB", (W, tab_h), "white")
d = ImageDraw.Draw(tab)
f_num, f_label = ImageFont.truetype(FONT_B, 40), ImageFont.truetype(FONT, 30)
d.text((40, 20), "タブ譜(線＝弦、数字＝押さえるフレット、0＝押さえない)", font=f_label, fill="black")
for k, name in enumerate(STRINGS):
    y = top + k * gap
    d.line([pad + LINE_START, y, pad + END_X, y], fill="black", width=2)
    d.text((40, y - 18), name, font=f_label, fill=(120, 120, 120))
d.line([pad + BAR_X, top, pad + BAR_X, top + gap * 5], fill="black", width=2)  # 小節線
d.line([pad + END_X, top, pad + END_X, top + gap * 5], fill="black", width=4)
for x0, (_, s, fret) in zip(NOTE_X, MOTIF):
    x, y = pad + x0, top + (s - 1) * gap
    t = str(fret)
    tw = d.textlength(t, font=f_num)
    d.rectangle([x - tw / 2 - 6, y - 24, x + tw / 2 + 6, y + 24], fill="white")
    d.text((x - tw / 2, y - 26), t, font=f_num, fill=(200, 60, 0))
canvas = Image.new("RGB", (W, staff.height + tab_h + 30), "white")
canvas.paste(staff, (pad, 10))
canvas.paste(tab, (0, staff.height + 30))
canvas.save(f"{out}/ex04-モチーフ-タブ譜.png")
print(f"{out}/ex04-モチーフ-タブ譜.png")

# --- コード譜 ---
CHORDS = [("G", 0), ("C", 2), ("D7", 4), ("G", 6)]  # (コードネーム, 何拍目から)
p = stream.Part()
p.append(clef.TrebleClef())
p.append(meter.TimeSignature("4/4"))
for i, (n, _, _) in enumerate(MOTIF):
    for name, at in CHORDS:
        if at == i:
            p.append(harmony.ChordSymbol(name))
    p.append(note.Note(n, quarterLength=1).transpose(12))  # 五線譜は縦譜の図と同じ高さで書く
base = f"{out}/ex05-モチーフ-コード譜"
export(p.makeNotation(), base, title="")
print(base + "-1.png")

# 音: メロディー(G4〜D5)と、和音を低く鳴らした伴奏
BEAT = 0.6
VOICING = {"G": ["G3", "B3", "D4"], "C": ["G3", "C4", "E4"], "D7": ["F#3", "A3", "C4", "D4"]}
BASS = {"G": "G2", "C": "C3", "D7": "D3"}


def freq(name):
    return note.Note(name).pitch.frequency


def pluck(f, sec=1.4, decay=2.5):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (decay + k)) / k for k in range(1, 7))
    return y * np.minimum(1, t / 0.003)


y = np.zeros(int((8 * BEAT + 2) * RATE))


def add(f, pos, gain, sec=1.4, decay=2.5):
    j = int(pos * BEAT * RATE)
    x = pluck(f, sec, decay) * gain
    y[j:j + len(x)] += x[:len(y) - j]


for i, (n, _, _) in enumerate(MOTIF):
    add(freq(n) * 2, i, 1.0)
for name, at in CHORDS:
    add(freq(BASS[name]), at, 0.5, 2.0, 1.2)
    for v in VOICING[name]:
        add(freq(v), at, 0.3, 2.0, 1.2)
wav = f"{out}/ex05-モチーフ-コード譜.wav"
print(_save(wav, y, 0.5))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
