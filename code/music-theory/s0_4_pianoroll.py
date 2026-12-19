"""段階0-4(#195): モチーフを、DAW のピアノロール(横が時間、縦が音の高さの画面)の形で描き、五線譜と上下に並べる。

モチーフは #191 で完成にしたリズムの形(ex17-休符を入れた案)。その MusicXML を読み、
音の始まり・長さ・高さから、ピアノロールの図を PIL で描く。DAW の画面をまねた説明用の図で、特定のソフトの画面ではない。
下の段には、MIDI の強さ(ベロシティ)を棒で描く。#191 の MIDI は強弱を書いていないので、すべて同じ高さになる。

ex01-ピアノロールと五線譜.png: 上が五線譜(#191 の図)、下がピアノロールと強さの棒

使い方: python s0_4_pianoroll.py <出力フォルダ>
"""
import sys

from music21 import converter
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1] if len(sys.argv) > 1 else "out"
SRC = "../../2026/11-29-AIと作曲するための音楽理論-03-段階0-2-音の長さと拍子記号を学ぶ/assets/ex17-休符を入れた案"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
NAMES = {0: "ド", 2: "レ", 4: "ミ", 5: "ファ", 7: "ソ", 9: "ラ", 11: "シ"}

score = converter.parse(SRC + ".musicxml")
notes = [(n.offset, n.quarterLength, n.pitch.midi, n.volume.velocity or 90, n.pitch.nameWithOctave)
         for n in score.flatten().notes]
beats = 8
lo, hi = 59, 69  # シ3 〜 ラ4

kb, row, beat_w, top = 150, 44, 170, 100
grid_w = beat_w * beats
H_roll = row * (hi - lo + 1)
vel_h = 150
W, H = kb + grid_w + 60, top + H_roll + 60 + vel_h + 70
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f, fb, fs = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT_B, 24), ImageFont.truetype(FONT, 22)
d.text((20, 18), "ピアノロール(横＝時間、縦＝音の高さ)", font=f, fill="black")

for m in range(lo, hi + 1):  # 鍵盤と横の帯
    y = top + (hi - m) * row
    black = m % 12 in (1, 3, 6, 8, 10)
    d.rectangle([kb, y, kb + grid_w, y + row], fill=(236, 236, 236) if black else (250, 250, 250))
    d.rectangle([20, y, kb - 10, y + row], fill=(40, 40, 40) if black else "white", outline=(150, 150, 150))
    if m % 12 in NAMES:
        d.text((30, y + 8), f"{NAMES[m % 12]}{m // 12 - 1}", font=fs, fill="black")
for i in range(beats * 4 + 1):  # 16分音符ごとの縦線。拍と小節は太く
    x = kb + i * beat_w / 4
    w, c = (4, (60, 60, 60)) if i % 16 == 0 else (2, (150, 150, 150)) if i % 4 == 0 else (1, (215, 215, 215))
    d.line([x, top, x, top + H_roll], fill=c, width=w)
for i in range(beats):
    d.text((kb + i * beat_w + 6, top - 30), f"{i // 4 + 1}小節 {i % 4 + 1}拍" if i % 4 == 0 else f"{i % 4 + 1}拍", font=fs, fill=(100, 100, 100))

for off, ql, m, vel, name in notes:  # 音の長方形
    x0, x1 = kb + off * beat_w, kb + (off + ql) * beat_w
    y = top + (hi - m) * row
    d.rounded_rectangle([x0 + 2, y + 4, x1 - 2, y + row - 4], radius=6, fill=(230, 120, 40), outline=(150, 60, 0), width=2)
    label = NAMES[m % 12]
    if d.textlength(label, font=fb) < x1 - x0 - 8:
        d.text((x0 + 8, y + 8), label, font=fb, fill="white")

vt = top + H_roll + 60  # 強さ(ベロシティ)の棒
d.text((20, vt - 6), "強さ\n(ベロシティ)", font=fs, fill="black")
d.rectangle([kb, vt, kb + grid_w, vt + vel_h], outline=(150, 150, 150))
for off, ql, m, vel, name in notes:
    x = kb + off * beat_w + 6
    h = vel / 127 * (vel_h - 10)
    d.rectangle([x, vt + vel_h - h, x + 10, vt + vel_h], fill=(230, 120, 40))
    d.text((x + 14, vt + vel_h - h - 4), str(vel), font=fs, fill=(100, 100, 100))

staff = Image.open(SRC + "-1.png").convert("RGB")
staff = staff.crop((0, 230, staff.width, staff.height))  # 上の題名の部分を切る
canvas = Image.new("RGB", (max(W, staff.width), staff.height + 60 + H), "white")
c = ImageDraw.Draw(canvas)
c.text((20, 10), "五線譜(#191 で完成にしたモチーフ)", font=f, fill="black")
canvas.paste(staff, (0, 50))
canvas.paste(img, (0, staff.height + 60))
dst = f"{out}/ex01-ピアノロールと五線譜.png"
canvas.save(dst)
print(dst, [(n[0], n[1], n[4], n[3]) for n in notes])
