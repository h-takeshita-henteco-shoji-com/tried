"""#212 の動画用に、全体図(ex00)の、説明している部分だけを明るくした図(ex19)を作る。使い方: python s3_3_overview_focus.py <assets のフォルダ>"""
import sys

from PIL import Image

out = sys.argv[1]
im = Image.open(f"{out}/ex00-全体図.png").convert("RGB")
W, H = im.size
# 明るくする四角(左, 上, 右, 下)。幅1660・高さ960の図での位置
TITLE = (805, 28, 1625, 128)
AREAS = [[(20, 28, 712, 128)], [TITLE], [(24, 165, 912, 380)], [(912, 165, 1442, 380)], [(1442, 165, 1622, 380)],
         [(24, 225, 382, 380)], [(380, 225, 560, 470), (20, 470, 1625, 935)]]
dark = Image.blend(im, Image.new("RGB", im.size, "#1e2430"), 0.62)
for k, rects in enumerate(AREAS, 1):
    fig = dark.copy()
    for a in rects:
        b = tuple(round(v * s) for v, s in zip(a, (W / 1660, H / 960) * 2))
        fig.paste(im.crop(b), b[:2])
    fig.save(f"{out}/ex19-全体図の説明-{k}.png")
print(W, H)
