"""段階0-4(#195): バヌー・ムーサー兄弟の自動で吹く笛(9世紀)の仕組みを、説明用に描いた模式図。

原典の図は失われている。仕組みは Mona Sanjakdar Chaarani「The Automatic Mechanical Hydraulic Organ of the Banu Musa ibn Shakir」
(Muslim Heritage、2021年)の本文による。部品の形と位置はAIが簡単にしたもので、復元図ではない。
  1. 水の流れが水車を回す。水の量で回る速さが変わる
  2. 水車が歯車を回し、ピンを打った大きな円筒をほぼ一定の速さで回す
  3. 円筒のピンが8本のレバーを押し上げ、レバーの先の弁が笛の穴を開け閉めする(9つ目の穴は常に開いている)
  4. 別の水の流れが2つの部屋に交互にたまり、押し出された空気が笛に送られて音が出る

ex04-バヌー・ムーサーの自動の笛.png

使い方: python s0_4_banumusa.py <出力フォルダ>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
W, H = 1600, 980
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f, fb, ft = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT_B, 28), ImageFont.truetype(FONT_B, 34)
BLUE, ORANGE, GRAY, DARK = (70, 140, 220), (220, 110, 30), (150, 150, 150), (50, 50, 50)

d.text((40, 25), "9世紀、バヌー・ムーサー兄弟の自動で吹く笛(仕組みの模式図)", font=ft, fill="black")

# 水の流れと水車
d.rectangle([60, 120, 260, 220], outline=DARK, width=3, fill=(220, 235, 250))
d.text((80, 150), "水のタンク", font=f, fill=DARK)
d.line([160, 220, 160, 330], fill=BLUE, width=10)
cx, cy, r = 160, 420, 90
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=DARK, width=4)
for k in range(8):
    import math
    a = k * math.pi / 4
    d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)], fill=DARK, width=3)
d.text((80, 525), "① 水車\n水の量で回る速さが変わる", font=f, fill=DARK)

# 歯車
d.line([cx + r, cy, 420, cy], fill=DARK, width=6)
d.ellipse([400, cy - 40, 480, cy + 40], outline=DARK, width=4)
d.text((360, cy + 55), "② 歯車", font=f, fill=DARK)

# 円筒とピン
x0, x1, y0, y1 = 520, 1000, 360, 480
d.rounded_rectangle([x0, y0, x1, y1], radius=40, outline=DARK, width=4, fill=(245, 235, 220))
d.line([480, cy, x0, cy], fill=DARK, width=6)
pins = [(560, 0), (610, 2), (650, 5), (700, 1), (760, 3), (800, 6), (860, 4), (910, 7), (950, 0)]
lever_x = [580 + i * 55 for i in range(8)]
for px, li in pins:
    d.rectangle([px, y0 - 18, px + 14, y0], fill=ORANGE)
d.text((x0 + 20, y1 + 15), "③ ピンを打った円筒(ゆっくり回る)\nピンの位置＝いつ、どの穴を開けるか", font=f, fill=DARK)

# レバーと笛
fy = 210
d.rounded_rectangle([540, fy - 25, 1200, fy + 25], radius=25, outline=DARK, width=4, fill=(250, 245, 230))
d.text((540, fy - 70), "笛(穴は9つ)", font=f, fill=DARK)
for i, lx in enumerate(lever_x):
    d.line([lx, y0 - 22, lx, fy + 25], fill=GRAY, width=4)
    d.ellipse([lx - 12, fy - 12, lx + 12, fy + 12], outline=DARK, width=3, fill="white")
d.ellipse([1040 - 12, fy - 12, 1040 + 12, fy + 12], outline=DARK, width=3, fill="white")
d.text((990, fy - 95), "9つ目の穴は\nいつも開いている", font=f, fill=DARK)
d.text((1020, 380), "④ 8本のレバー\nピンに押されると、\n先の弁が穴を開け閉めする", font=f, fill=DARK)

# 空気
ax, ay = 1180, 560
d.rectangle([ax, ay, ax + 150, ay + 160], outline=DARK, width=3, fill=(220, 235, 250))
d.rectangle([ax + 170, ay, ax + 320, ay + 160], outline=DARK, width=3, fill=(235, 242, 250))
d.text((ax + 10, ay + 170), "⑤ 2つの部屋に水が交互にたまり、\n押し出された空気を笛に送る", font=f, fill=DARK)
d.line([ax + 160, ay, ax + 160, fy], fill=(120, 180, 120), width=8)
d.line([ax + 160, fy, 1200, fy], fill=(120, 180, 120), width=8)
d.text((ax + 175, 250), "空気", font=fb, fill=(80, 150, 80))

d.text((40, 880), "原典の図は失われている。仕組みは Muslim Heritage の M. S. Chaarani の解説(2021年)による。\n部品の形と位置は説明のために簡単にしたもので、復元図ではない。", font=f, fill=(110, 110, 110))
dst = f"{out}/ex04-バヌー・ムーサーの自動の笛.png"
img.save(dst)
print(dst)
