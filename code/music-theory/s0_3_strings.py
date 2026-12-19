"""段階0-3(#192): 平調子の箏の13本の弦の名前と高さを並べた図。

弦の名前と数え方(奏者の反対側から一〜十、斗、為、巾)は「和楽器の手引き」(wagaku.jonkara.com)、
平調子の各弦の高さ(一＝D4)は Wikipedia「平調子」による。
一と五が同じレ(D4)であること、モチーフのドとシを九の弦の押し手で出すことに印を付ける。

使い方: python s0_3_strings.py <出力フォルダ>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
STRINGS = [("一", "レ", "D4"), ("二", "ソ", "G3"), ("三", "ラ", "A3"), ("四", "ラ#", "A#3"), ("五", "レ", "D4"),
           ("六", "レ#", "D#4"), ("七", "ソ", "G4"), ("八", "ラ", "A4"), ("九", "ラ#", "A#4"), ("十", "レ", "D5"),
           ("斗", "レ#", "D#5"), ("為", "ソ", "G5"), ("巾", "ラ", "A5")]
SAME, OSHI = {0, 4}, {8}
cell, left, top = 110, 60, 110
W, H = left * 2 + cell * 13, top + 420
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f_big, f_mid, f_small = ImageFont.truetype(FONT_B, 60), ImageFont.truetype(FONT_B, 38), ImageFont.truetype(FONT, 28)
d.text((left, 30), "平調子の箏の13本の弦(左が奏者から遠い側)", font=f_small, fill="black")
for i, (name, kana, pitch) in enumerate(STRINGS):
    x = left + i * cell
    color = (0, 90, 200) if i in SAME else (200, 60, 0) if i in OSHI else "black"
    d.line([x + cell / 2, top + 170, x + cell / 2, top + 260], fill=(150, 150, 150), width=3)  # 弦
    for txt, f, y in ((name, f_big, top), (kana, f_mid, top + 80), (pitch, f_small, top + 128)):
        tw = d.textlength(txt, font=f)
        d.text((x + (cell - tw) / 2, y), txt, font=f, fill=color)
d.text((left, top + 290), "青: 一と五は、どちらも同じレ(D4)", font=f_small, fill=(0, 90, 200))
d.text((left, top + 335), "橙: 九(ラ#)を押して、半音上げるとシ、全音上げるとド(押し手)", font=f_small, fill=(200, 60, 0))
dst = f"{out}/ex00-平調子の弦.png"
img.save(dst)
print(dst)
