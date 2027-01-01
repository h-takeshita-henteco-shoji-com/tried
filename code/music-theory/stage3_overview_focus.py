"""段階3の回の動画用に、全体図(ex00)の、説明している部分だけを明るくした図を作る(#213)。s3_3_overview_focus.py(#212)を、どの回でも使えるようにした。

作る図: 1 段階1・2、2 段階3、3 左のまとまり、4 真ん中のまとまり、5 右端、6 今回より前の回、7 今回
使い方: python stage3_overview_focus.py <assets のフォルダ> <段階3の何回目か(2〜9)> <図の番号(例 ex20)>
"""
import sys

from PIL import Image

out, n, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
im = Image.open(f"{out}/ex00-全体図.png").convert("RGB")
W, H = im.size
STEP = 177  # 1回分の箱の幅。四角は(左, 上, 右, 下)で、幅1660・高さ960の図での位置
AREAS = [[(20, 28, 712, 128)], [(805, 28, 1625, 128)], [(24, 165, 912, 380)], [(912, 165, 1442, 380)], [(1442, 165, 1622, 380)],
         [(24, 225, 28 + STEP * (n - 1), 380)], [(26 + STEP * (n - 1), 225, 29 + STEP * n, 470), (20, 470, 1625, 935)]]
dark = Image.blend(im, Image.new("RGB", im.size, "#1e2430"), 0.62)
for k, rects in enumerate(AREAS, 1):
    fig = dark.copy()
    for a in rects:
        b = tuple(round(v * s) for v, s in zip(a, (W / 1660, H / 960) * 2))
        fig.paste(im.crop(b), b[:2])
    fig.save(f"{out}/{name}-全体図の説明-{k}.png")
print(W, H)
