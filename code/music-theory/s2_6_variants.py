"""段階2-6(#209)の座学: 「ちょうちょう」を、これまでの音階と音律に変換して聴き比べる。

「ちょうちょう」の旋律は ド レ ミ ファ ソ の5音だけを使う。形(二部形式、16小節)はそのままにして、
5音それぞれの高さ(ドからのセント)だけを入れ替える。
5音の音階(民謡音階、都節、スレンドロ)は、ド レ ミ ファ ソ を、その音階の5音へ下から順に当てる。
ブルースは、ミをミ♭(300)にして、350セントまで滑らせる(#208 の案B と同じ)。

ex10-ちょうちょうの5音の高さ: 版ごとの5音の高さを、セントの目盛りに並べる
ex11-ちょうちょうを音階で変える: 長音階 → ドリア → フリギア → バイラヴ → 民謡音階 → 都節 → ブルース(12平均律)
ex12-ちょうちょうを音律で変える: 12平均律 → ピタゴラス音律 → 純正律 → 53分割のヒジャーズ → スレンドロ(長音階の5音)
低音は、小節ごとに、ドとソに当たる音(ex09 と同じ和音の付け方)
使い方: python s2_6_variants.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63


def c(r):
    return 1200 * np.log2(r)


DEG = ["ド", "レ", "ミ", "ファ", "ソ"]
# 版の名前、5音の高さ(ド レ ミ ファ ソ に当てるセント)、5音の名前、ミを滑らせる先
SCALES = [
    ("長音階(原曲)", [0, 200, 400, 500, 700], "ド レ ミ ファ ソ", None),
    ("ドリア旋法(#204)", [0, 200, 300, 500, 700], "ド レ ミ♭ ファ ソ", None),
    ("フリギア旋法(#204)", [0, 100, 300, 500, 700], "ド レ♭ ミ♭ ファ ソ", None),
    ("バイラヴ(#205)", [0, 100, 400, 500, 700], "ド レ♭ ミ ファ ソ", None),
    ("民謡音階(#207。5音を順に当てる)", [0, 300, 500, 700, 1000], "ド ミ♭ ファ ソ シ♭", None),
    ("都節(#207。5音を順に当てる)", [0, 100, 500, 700, 800], "ド レ♭ ファ ソ ラ♭", None),
    ("ブルース(#208。ミ♭を350まで滑らせる)", [0, 200, 300, 500, 700], "ド レ ミ♭↗ ファ ソ", 350),
]
TUNINGS = [
    ("12平均律", [0, 200, 400, 500, 700], "ド レ ミ ファ ソ", None),
    ("ピタゴラス音律(#200)", [0, c(9 / 8), c(81 / 64), c(4 / 3), c(3 / 2)], "ド レ ミ ファ ソ", None),
    ("純正律", [0, c(9 / 8), c(5 / 4), c(4 / 3), c(3 / 2)], "ド レ ミ ファ ソ", None),
    ("53分割のヒジャーズ(#206)", [0, 1200 * 5 / 53, 1200 * 17 / 53, 1200 * 22 / 53, 1200 * 31 / 53], "ド レ♭ ミ ファ ソ", None),
    ("スレンドロ(#203。5等分の型、5音を順に当てる)", [0, 240, 480, 720, 960], "1 2 3 5 6", None),
]

# ---- ex10 5音の高さ ----
fig, axes = plt.subplots(len(SCALES) + len(TUNINGS) + 1, 1, figsize=(10, 11.5))
items = [(v, "s") for v in SCALES] + [(None, None)] + [(v, "t") for v in TUNINGS]
for ax, (v, kind) in zip(axes, items):
    ax.axis("off")
    ax.set_xlim(-20, 1080)
    ax.set_ylim(-1, 1.35)
    if v is None:
        ax.text(0, 0, "ここから下は、音律を変える(音階は長音階の5音)", fontsize=11, color="#555")
        continue
    name, cs, names, bend = v
    for k in range(11):
        ax.plot([100 * k, 100 * k], [-0.18, 0.18], color="#ccc", lw=1)
    ax.axhline(0, color="#999", lw=0.8)
    for x, n in zip(cs, names.split()):
        ax.plot(x, 0, "o", color="#4a7fd6", ms=9)
        ax.text(x, 0.35, n, ha="center", fontsize=9)
        ax.text(x, -0.75, f"{x:.0f}", ha="center", fontsize=7.5, color="#555")
    if bend:
        ax.annotate("", xy=(bend, 0), xytext=(300, 0), arrowprops=dict(arrowstyle="->", color="#d00000", lw=2))
    ax.text(-20, 1.0, name, fontsize=10)
fig.text(0.5, 0.005, "「ちょうちょう」の ド レ ミ ファ ソ に当てた高さ(ドからのセント)。灰色の目盛り ＝ 12平均律(100セントごと)",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.015, 1, 1))
fig.savefig(f"{out}/ex10-ちょうちょうの5音の高さ.png", dpi=120)
plt.close(fig)

# ---- 旋律(ex08 と同じ。音は ド レ ミ ファ ソ を 0〜4 の番号で) ----
E8, Q, H = 0.5, 1.0, 2.0
A = [(4, E8), (2, E8), (2, Q), (3, E8), (1, E8), (1, Q), (0, E8), (1, E8), (2, E8), (3, E8), (4, E8), (4, E8), (4, Q)]
A2 = [(4, E8), (2, E8), (2, Q), (3, E8), (1, E8), (1, Q), (0, E8), (2, E8), (4, E8), (4, E8), (2, E8), (2, E8), (2, Q)]
B = [(1, E8)] * 5 + [(2, E8), (3, Q)] + [(2, E8)] * 5 + [(3, E8), (4, Q)]
A3 = A2[:9] + [(4, E8), (0, H)]
MELODY = A + A2 + B + A3
BASS = ["I", "V", "I", "V", "I", "V", "I", "I", "V", "V", "I", "V", "I", "V", "I", "I"]
BEAT = 0.36


def tone(c0, sec, amp=0.6, c1=None):
    t = np.arange(int(RATE * sec)) / RATE
    cc = c0 if c1 is None else c0 + (c1 - c0) * np.clip((t - 0.03) / max(sec * 0.6, 0.05), 0, 1)
    ph = 2 * np.pi * np.cumsum(C4 * 2 ** (cc / 1200) * np.ones_like(t)) / RATE
    y = sum(a * np.sin(k * ph) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.05)


def render(cs, bend):
    mel = np.concatenate([tone(cs[d], s * BEAT, c1=(bend if (bend and d == 2) else None)) for d, s in MELODY])
    bar = 2 * BEAT
    v = cs[4] - 1200 - (1200 if cs[4] > 750 else 0)  # ソに当たる音を、ドより低い低音にする
    bass = np.concatenate([tone(cs[0] - 1200 if b == "I" else v, bar, 0.35) for b in BASS])
    n = max(len(mel), len(bass))
    y = np.zeros(n + int(RATE * 1.0))
    y[:len(mel)] += mel
    y[:len(bass)] += bass
    return y


for fname, group in [("ex11-ちょうちょうを音階で変える", SCALES), ("ex12-ちょうちょうを音律で変える", TUNINGS)]:
    w = f"{out}/{fname}.wav"
    _save(w, np.concatenate([render(cs, bend) for _, cs, _, bend in group]), 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
