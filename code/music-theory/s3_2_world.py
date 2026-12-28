"""段階3-2(#211)の座学の補い: 地域ごとのリズムの1周期を、低い音と高い音の位置で比べる。

ex11-地域ごとのリズムの型(図)、ex12-地域ごとのリズムの型の音(8ビート → サンバ → マクスーム → 西アフリカのベル → ティーンタール)
音色は合成で、実際の楽器の音ではない。確かめるのは、低い音と高い音の位置だけ。
使い方: python s3_2_world.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track
from tone import RATE

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
DARK, ORANGE, GRAY = "#4a7fd6", "#f0a840", "#cccccc"

BELL = [i for i, c in enumerate("X.X.XX.X.X.X") if c == "X"]
THEKA = "Dha Dhin Dhin Dha Dha Dhin Dhin Dha Dha Tin Tin Ta Ta Dhin Dhin Dha".split()
LOW16 = [i for i, b in enumerate(THEKA) if b.startswith("Dh")]
# 名前, 升目の数, 拍の区切り, 低い音, 高い音, 升目に書く文字, 説明
R = [("バックビート\n(アメリカ)", 8, 2, [0, 4], [2, 6], {}, "低い音が強い拍(1と3)、高い音が弱い拍(2と4)。ハイハットは省いた"),
     ("サンバ\n(ブラジル)", 2, 1, [1], [0], {0: "2番目のスルド", 1: "1番目のスルド(一番低い)"}, "2拍で1周。一番低い太鼓が、弱い2拍目を強める"),
     ("マクスーム\n(エジプトなど)", 8, 2, [0, 4], [1, 3, 6], {0: "ドゥム", 1: "タク", 3: "タク", 4: "ドゥム", 6: "タク"}, "低いドゥムと高いタクの並びが、リズムの型になる"),
     ("ベル\n(西アフリカ)", 12, 3, [], BELL, {}, "低い太鼓でなく、ベルの7つの音が、全員の基準になる"),
     ("ティーンタール\n(北インド)", 16, 4, LOW16, list(range(16)), dict(enumerate(THEKA)), "16拍で1周。10〜13拍目だけ、低い音が消える")]
fig, ax = plt.subplots(figsize=(14, 9.2))
for i, (name, n, g, low, high, txt, note) in enumerate(R):
    y, w = 8.2 - i * 1.85, 16 / n
    ax.text(0, y + 1.12, note, fontsize=11)
    ax.text(-0.3, y + 0.5, name, ha="right", va="center", fontsize=11, fontweight="bold")
    for p in range(n):
        for hits, yy, c in ((high, y + 0.5, ORANGE), (low, y, DARK)):
            ax.add_patch(Rectangle((p * w, yy), w, 0.5, facecolor=c if p in hits else "white", edgecolor=GRAY, lw=0.7))
        if p in txt:
            ax.text((p + 0.5) * w, y - 0.2, txt[p], ha="center", va="center", fontsize=9, color="#444")
    for b in range(0, n + 1, g):
        ax.plot([b * w] * 2, [y - 0.04, y + 1.04], color="#000", lw=2 if b in (0, n) else 1)
ax.text(8, 9.85, "橙 = 高い音　青 = 低い音。横幅は、それぞれの1周期(1周期の時間の長さは、同じではない)", ha="center", fontsize=11, color="#444")
ax.set_xlim(-2.6, 16.2)
ax.set_ylim(0.3, 10.1)
ax.axis("off")
fig.savefig(f"{out}/ex11-地域ごとのリズムの型.png", dpi=140, bbox_inches="tight")


def tone(f, sec, d, bend=0.0, parts=((1, 1),)):
    t = np.arange(int(RATE * sec)) / RATE
    ph = 2 * np.pi * np.cumsum(f * (1 + bend * np.exp(-t * 25))) / RATE
    return sum(a * np.sin(r * ph) for r, a in parts) * np.exp(-t * d) * np.minimum(1, t / 0.002)


SURDO1, SURDO2 = tone(62, 0.9, 5, 0.3), tone(88, 0.7, 7, 0.3)
DUM, TAK = tone(95, 0.5, 9, 0.4), tone(900, 0.12, 45, 0, ((1, 1), (1.7, 0.6), (2.6, 0.4)))
BELLS = tone(1100, 0.35, 14, 0, ((1, 1), (1.5, 0.6), (2.7, 0.3)))
NA, GE = tone(520, 0.45, 9, 0, ((1, 1), (2, 0.6), (3, 0.35))), tone(85, 0.7, 5, -0.25)

t = Track(110)
at = 0.0


def loop(cycles, length, hits):
    """hits = [(1周期の中の拍の位置, 音, 大きさ)]"""
    global at
    for _ in range(cycles):
        for p, x, g in hits:
            t.add(x, at + p, g)
        at += length
    print("終わり", round(at * t.beat, 1), "秒")
    at += 2


loop(4, 4, [(e / 2, HAT, 0.22) for e in range(8)] + [(b, KICK, 0.9) for b in (0, 2)] + [(b, SNARE, 0.5) for b in (1, 3)])
loop(8, 2, [(0, SURDO2, 0.55), (1, SURDO1, 1.0)] + [(k / 4, HAT, 0.2 if k % 4 in (0, 3) else 0.1) for k in range(8)])
loop(4, 4, [(p / 2, DUM, 0.9) for p in (0, 4)] + [(p / 2, TAK, 0.5) for p in (1, 3, 6)])
loop(4, 4, [(p / 3, BELLS, 0.5) for p in BELL])
loop(2, 16, [(p, NA, 0.4) for p in range(16)] + [(p, GE, 0.8) for p in LOW16])
t.save(f"{out}/ex12-地域ごとのリズムの型の音.wav")
