"""段階0-2(#191): 8分音符1つを1文字にして、4分の3拍子と8分の6拍子の区切り方を楽譜で見せる図。

4分の3拍子は「あめ・あめ・あめ」(2文字×3)、8分の6拍子は「ばなな・ばなな」(3文字×2)。
どちらも1小節に8分音符6つ。強く感じる文字(拍の頭)にアクセント記号を付ける。
楽譜は MuseScore で書き出し、2段に並べて v-あめとばなな.png にする(動画用)。

使い方: python s0_2_ame_banana.py <出力フォルダ>
"""
import os
import sys

from music21 import articulations, clef, meter, note, stream
from PIL import Image, ImageDraw, ImageFont

from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
ROWS = [("3/4", "4分の3拍子", ["あ", "め"], "あめ・あめ・あめ　2文字×3"),
        ("6/8", "8分の6拍子", ["ば", "な", "な"], "ばなな・ばなな　3文字×2")]

pngs = []
for ts, name, word, _ in ROWS:
    p = stream.Part()
    p.append(clef.TrebleClef())
    p.append(meter.TimeSignature(ts))
    for i in range(12):  # 2小節
        n = note.Note("C5", quarterLength=0.5)
        n.lyric = word[i % len(word)]
        if i % len(word) == 0:
            n.articulations.append(articulations.Accent())
        p.append(n)
    base = f"{out}/v-{name}-あめばなな"
    export(p.makeNotation(), base, title="")
    pngs.append(base + "-1.png")  # glob はファイル名の濁点の表し方の違いで外れることがあるので、名前を直に組む

# 2段に並べ、左上に拍子の名前と言葉を書く
imgs = [Image.open(f).convert("RGB") for f in pngs]
font = ImageFont.truetype(FONT, 56)
label_h, pad = 90, 40
w = max(i.width for i in imgs) + pad * 2
h = sum(i.height + label_h + pad for i in imgs) + pad
canvas = Image.new("RGB", (w, h), "white")
d = ImageDraw.Draw(canvas)
y = pad
for img, (_, name, _, words) in zip(imgs, ROWS):
    d.text((pad, y), f"{name}　{words}", font=font, fill="black")
    y += label_h
    canvas.paste(img, (pad, y))
    y += img.height + pad
dst = os.path.join(out, "v-あめとばなな.png")
canvas.save(dst)
print(dst)
