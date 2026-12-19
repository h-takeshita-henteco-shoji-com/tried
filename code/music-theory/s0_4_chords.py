"""段階0-4(#195): #192 で持ち越したコード譜の和音を、ピアノロールに打ち込んで聴く。

メロディーは #192 のコード譜と同じ、ソから始めて移したモチーフ(ソ レ ド シ ラ ド シ レ、4分音符8つ)。
案A: #192 で AI が付けた G C | D7 G(最後は G に戻る)
案B: 比べるための案。G C | G D7(最後を D7 で止め、まだ続く感じを残す)
和音の音の並べ方(どの高さで鳴らすか)は #192 と同じ。G＝ソ シ レ、C＝ソ ド ミ、D7＝ファ# ラ ド レ、低音は根音。

ex03-a-和音のピアノロール-案A.png / ex03-b-和音のピアノロール-案B.png: メロディー(橙)と和音(青)のピアノロール
ex03-b-和音-案B.mp3: 案Bの音(案Aの音は #192 の ex05-モチーフ-コード譜.mp3 と同じ作り方で、ここでも ex03-a-和音-案A.mp3 として作る)

使い方: python s0_4_chords.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import note
from PIL import Image, ImageDraw, ImageFont

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
MELODY = ["G4", "D5", "C5", "B4", "A4", "C5", "B4", "D5"]
VOICING = {"G": ["G3", "B3", "D4"], "C": ["G3", "C4", "E4"], "D7": ["F#3", "A3", "C4", "D4"]}
BASS = {"G": "G2", "C": "C3", "D7": "D3"}
PLANS = {"A": [("G", 0), ("C", 2), ("D7", 4), ("G", 6)], "B": [("G", 0), ("C", 2), ("G", 4), ("D7", 6)]}
NAMES = {0: "ド", 2: "レ", 4: "ミ", 5: "ファ", 7: "ソ", 9: "ラ", 11: "シ"}
midi = lambda n: note.Note(n).pitch.midi


def draw(plan, path):
    events = [(i, 1, midi(n), "mel") for i, n in enumerate(MELODY)]
    for name, at in PLANS[plan]:
        events += [(at, 2, midi(v), "chd") for v in VOICING[name] + [BASS[name]]]
    lo, hi = min(e[2] for e in events) - 1, max(e[2] for e in events) + 1
    kb, row, bw, top = 130, 22, 180, 90
    W, H = kb + bw * 8 + 40, top + row * (hi - lo + 1) + 40
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    f, fs, fb = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18), ImageFont.truetype(FONT_B, 24)
    chords = " ".join(n for n, _ in PLANS[plan][:2]) + " | " + " ".join(n for n, _ in PLANS[plan][2:])
    d.text((20, 15), f"案{plan}　{chords}　(橙＝メロディー、青＝和音)", font=f, fill="black")
    for m in range(lo, hi + 1):
        y = top + (hi - m) * row
        black = m % 12 in (1, 3, 6, 8, 10)
        d.rectangle([kb, y, kb + bw * 8, y + row], fill=(236, 236, 236) if black else (250, 250, 250))
        if m % 12 == 0 or m % 12 == 7:
            d.text((20, y), f"{NAMES[m % 12]}{m // 12 - 1}", font=fs, fill="black")
    for i in range(9):
        x = kb + i * bw
        d.line([x, top, x, H - 40], fill=(60, 60, 60) if i % 4 == 0 else (170, 170, 170), width=4 if i % 4 == 0 else 2)
    for name, at in PLANS[plan]:
        d.text((kb + at * bw + 8, top - 36), name, font=fb, fill=(30, 90, 200))
    for off, ql, m, kind in events:
        x0, x1, y = kb + off * bw, kb + (off + ql) * bw, top + (hi - m) * row
        fill = (230, 120, 40) if kind == "mel" else (90, 150, 230)
        d.rectangle([x0 + 2, y + 2, x1 - 2, y + row - 2], fill=fill, outline=(60, 60, 60))
    img.save(path)
    print(path)


def pluck(f, sec=1.4, decay=2.5):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (decay + k)) / k for k in range(1, 7))
    return y * np.minimum(1, t / 0.003)


def sound(plan, name):
    beat = 0.6
    y = np.zeros(int((8 * beat + 2) * RATE))

    def add(f, pos, gain, sec=1.4, decay=2.5):
        j = int(pos * beat * RATE)
        x = pluck(f, sec, decay) * gain
        y[j:j + len(x)] += x[:len(y) - j]

    for i, n in enumerate(MELODY):
        add(note.Note(n).pitch.frequency, i, 1.0)
    for c, at in PLANS[plan]:
        add(note.Note(BASS[c]).pitch.frequency, at, 0.5, 2.0, 1.2)
        for v in VOICING[c]:
            add(note.Note(v).pitch.frequency, at, 0.3, 2.0, 1.2)
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)


draw("A", f"{out}/ex03-a-和音のピアノロール-案A.png")
draw("B", f"{out}/ex03-b-和音のピアノロール-案B.png")
sound("A", "ex03-a-和音-案A")
sound("B", "ex03-b-和音-案B")
