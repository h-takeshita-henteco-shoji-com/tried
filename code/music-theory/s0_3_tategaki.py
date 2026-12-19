"""段階0-3(#192): モチーフを、五線譜と箏の縦譜(生田流の縦書きの楽譜をまねた図)で並べる。

モチーフ「ド ソ ファ ミ レ ファ ミ ソ」を、平調子の箏で弾けるようにソから始めて移した(ソ レ ド シ ラ ド シ レ)。
平調子(一の糸=D4)の各弦の音は Wikipedia「平調子」による。
  一 D4  二 G3  三 A3  四 A#3  五 D4  六 D#4  七 G4  八 A4  九 A#4  十 D5  斗 D#5  為 G5  巾 A5
平調子にない音は、押し手(左手で弦を押して音を上げる)で出す。ド=九を全音上げ(オ)、シ=九を半音上げ(ヲ)。
縦譜の決まり(右の列から読む、1マス=1拍、二重線で小節を区切る、押し手は弦の名前の左に書く)は、
箏の楽譜の解説ページ(koto-shami.info、jonkara.com)による。図は説明のための簡単なもので、実際の楽譜の体裁とは違う。

ex02-モチーフ-五線譜: 4分の4拍子、すべて4分音符(段階0-2 の ex15 と同じ形を、ソから始めて移したもの)
ex02-モチーフ-縦譜: 同じ音を、弦の名前と押し手の記号で書いた図
ex02-五線譜と縦譜: 2つを左右に並べた図(右が縦譜)

使い方: python s0_3_tategaki.py <出力フォルダ>
"""
import sys

from music21 import clef, meter, note, stream
from PIL import Image, ImageDraw, ImageFont

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"

# (音, 弦の名前, 押し手の記号)
MOTIF = [("G4", "七", ""), ("D5", "十", ""), ("C5", "九", "オ"), ("B4", "九", "ヲ"),
         ("A4", "八", ""), ("C5", "九", "オ"), ("B4", "九", "ヲ"), ("D5", "十", "")]

# 五線譜
p = stream.Part()
p.append(clef.TrebleClef())
p.append(meter.TimeSignature("4/4"))
for n, _, _ in MOTIF:
    p.append(note.Note(n, quarterLength=1))
base = f"{out}/ex02-モチーフ-五線譜"
export(p.makeNotation(), base, title="")
staff = Image.open(base + "-1.png").convert("RGB")

# 縦譜: 1列に2小節(8拍)。上から下へ読む
cell, top, left = 120, 150, 60
w, h = left * 2 + cell + 200, top + cell * 8 + 120
tate = Image.new("RGB", (w, h), "white")
d = ImageDraw.Draw(tate)
f_big, f_small, f_label = ImageFont.truetype(FONT_B, 72), ImageFont.truetype(FONT_B, 40), ImageFont.truetype(FONT, 34)
d.text((left, 40), "縦譜(上から下へ)", font=f_label, fill="black")
x0 = left + 90
for i, (_, string, oshi) in enumerate(MOTIF):
    y0 = top + i * cell
    d.rectangle([x0, y0, x0 + cell, y0 + cell], outline="black", width=2)
    tw = d.textlength(string, font=f_big)
    d.text((x0 + (cell - tw) / 2, y0 + 18), string, font=f_big, fill="black")
    if oshi:
        d.text((x0 - 52, y0 + 34), oshi, font=f_small, fill=(200, 60, 0))  # 押し手は弦の名前の左
    d.text((x0 + cell + 20, y0 + 40), f"{i + 1}拍", font=f_label, fill=(120, 120, 120))
for b in (0, 4, 8):  # 小節の区切りは二重線
    y = top + b * cell
    d.line([x0 - 10, y - 4, x0 + cell + 10, y - 4], fill="black", width=3)
    d.line([x0 - 10, y + 4, x0 + cell + 10, y + 4], fill="black", width=3)
tate.save(f"{out}/ex02-モチーフ-縦譜.png")

# 並べる。左に五線譜と音名、右に縦譜と凡例
legend = ["音名　ソ レ ド シ ラ ド シ レ", "", "平調子(一の糸＝レ)の箏", "七＝ソ　八＝ラ　九＝ラ#　十＝レ",
          "", "オ＝弦を押して全音上げる", "ヲ＝弦を押して半音上げる", "九にオ＝ド　九にヲ＝シ"]
W = staff.width + tate.width + 120
H = max(staff.height + 520, tate.height)
canvas = Image.new("RGB", (W, H), "white")
c = ImageDraw.Draw(canvas)
c.text((40, 40), "五線譜(左から右へ)", font=f_label, fill="black")
canvas.paste(staff, (20, 130))
for k, line in enumerate(legend):
    c.text((60, 130 + staff.height + 110 + k * 52), line, font=f_label, fill=(200, 60, 0) if "＝弦" in line else "black")
canvas.paste(tate, (staff.width + 100, 0))
dst = f"{out}/ex02-五線譜と縦譜.png"
canvas.save(dst)
print(dst)
