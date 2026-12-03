"""段階0-1(#190): 半音の係数 2^(1/12) を変えると、どう聴こえるか。

実験1 係数だけ変える: ドレミファソラシドの「段の数」(0,2,4,5,7,9,11,12)はそのまま、
      1段の幅を 2^(1/N) に変える。N=12 が今の平均律。N=24 なら幅が半分、N=6 なら倍。
      N≠12 では、12段上がっても周波数が2倍にならず、最後のドがオクターブからずれる。
実験2 オクターブの分け方を変える: 1オクターブを N 等分し、ドレミに一番近い段を選ぶ。
      最後のドは必ず2倍になる。N=5・7 では、近い段が重なって同じ音になる音名がある。
      どちらも共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)で鳴らす。
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from motif import MOTIF
from tone import write_wav

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
SCALE = [0, 2, 4, 5, 7, 9, 11, 12]  # ドレミファソラシドの、12平均律での段の数
SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
motif_steps = [SEMI[p[0]] + 12 * (int(p[1]) - 4) for p in MOTIF]


def tones(steps, freq_of):
    return [(freq_of(s), 0.42) for s in steps]


# 実験1: 段の数はそのまま、1段の幅だけを変える
for n in (24, 12, 9, 6):
    f = lambda s, n=n: C4 * 2 ** (s / n)
    notes = tones(SCALE, f) + [([], 0.8)] + tones(motif_steps, f)
    write_wav(f"{out}/ex12-係数だけ変える-N{n}.wav", notes)
    print(f"実験1 N={n}: 最後のド={f(12):.1f}Hz(本来は{2 * C4:.1f}Hz)")

# 実験2: オクターブを N 等分し、ドレミに一番近い段を選ぶ
nearest = lambda s, n: round(s * n / 12)
for n in (12, 19, 7, 5):
    f = lambda s, n=n: C4 * 2 ** (nearest(s, n) / n)
    notes = tones(SCALE, f) + [([], 0.8)] + tones(motif_steps, f)
    write_wav(f"{out}/ex13-オクターブをN等分-N{n}.wav", notes)
    print(f"実験2 N={n}: ドレミファソラシドの段={[nearest(s, n) for s in SCALE]}")

# 図: 実験2の各 N で、ドレミファソラシドがどの高さに来るか
names = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"]
fig, ax = plt.subplots(figsize=(9, 3.6))
for row, n in enumerate((12, 19, 7, 5)):
    y = -row
    for k in range(n + 1):  # その分け方の全部の段(灰色の目盛り)
        ax.plot([k / n * 12] * 2, [y - 0.18, y + 0.18], color="#bbbbbb", lw=1)
    for s, name in zip(SCALE, names):  # ドレミに選んだ段(赤)
        x = nearest(s, n) / n * 12
        ax.plot(x, y, "o", color="#d00000", ms=7)
        if row == 0:
            ax.text(s, 0.45, name, ha="center", fontsize=11)
    ax.text(-0.6, y, f"{n}等分", ha="right", va="center", fontsize=12)
ax.set_xlim(-2.6, 12.6)
ax.set_ylim(-3.6, 0.9)
ax.axis("off")
ax.set_title("オクターブの分け方を変えたとき、ドレミに選ばれる高さ(赤)", fontsize=13)
fig.savefig(f"{out}/ex13-オクターブをN等分.png", dpi=200, bbox_inches="tight")
