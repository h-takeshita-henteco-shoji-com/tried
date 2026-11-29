"""段階0-1(#190): 12平均律の数式を画像にする(noteは数式を書けないため)。

ex28: 半音1つの倍率 r は、12回かけて2倍になる数。r = 12乗根2 = 2^(1/12)
ex29: 指数で書くと、半音の数の足し算になる。2^(3/12) × 2^(4/12) = 2^(7/12)
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
plt.rcParams["mathtext.fontset"] = "cm"

out = sys.argv[1] if len(sys.argv) > 1 else "out"
GRAY, ORANGE = "#555555", "#e07b00"


def render(path, lines, height):
    """lines: (y, 文字列, 文字の大きさ, 色) の並び。文字列の $...$ は数式になる"""
    fig = plt.figure(figsize=(10, height))
    for y, text, size, color in lines:
        fig.text(0.5, y, text, ha="center", va="center", fontsize=size, color=color)
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    plt.close(fig)


render(f"{out}/ex28-半音1つの倍率.png", [
    (0.88, "半音1つで $r$ 倍になるとする。12回上がると、ちょうど2倍(1オクターブ)", 15, GRAY),
    (0.66, r"$r^{12} = 2$", 30, "black"),
    (0.42, r"$r = \sqrt[12]{2} = 2^{\frac{1}{12}} \approx 1.0595$", 30, ORANGE),
    (0.14, r"ドから半音 $n$ 個上の音の周波数 $=$ ドの周波数 $\times\ 2^{\frac{n}{12}}$", 18, "black"),
], 4.2)

render(f"{out}/ex29-指数は足し算になる.png", [
    (0.80, "半音3つ上がって、さらに半音4つ上がる", 15, GRAY),
    (0.45, r"$2^{\frac{3}{12}} \times 2^{\frac{4}{12}} = 2^{\frac{3+4}{12}} = 2^{\frac{7}{12}}$", 30, "black"),
    (0.12, "かけ算が、指数(肩に乗った数 = 半音の数)の足し算になる。合わせて半音7つ = ソ", 15, ORANGE),
], 3.0)
print("ok")
