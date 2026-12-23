"""段階2-5(#208)の座学: ブルーノート、マイナー・ペンタトニック、ブルース・スケール。

主音はドにそろえる(Cross Road Blues の実際の調はロ(B)。比べやすいようにドへ移した)。
ex01-ペンタトニックとブルース・スケール: ドのマイナー・ペンタトニック(ド ミ♭ ファ ソ シ♭)と、ソ♭を足したブルース・スケールを鍵盤に。隣の音のあいだが半音いくつか
ex02-ブルーノートの高さ: 3度、5度、7度で、ピアノ(12平均律)の高さと、ブルーノートとして報告されている高さ(純正な比)を、セントの目盛りに並べる
ex03-ブルース・スケールの音: 低いドを鳴らし続け、ブルース・スケールを上がって下がる(12平均律)
ex04-3度を比べる音: 低いドの上で、ミ♭(300) → 316 → 350 → 純正な長3度386 → ミ(400) を順に。最後に、ミ♭からミへ音を滑らせる
ex05-7度を比べる音: 低いドの上で、7:4(969) → シ♭(1000) → 9:5(1018)
ex10-ペンタトニックの作り方: 完全5度を4回積む(ド ソ レ ラ ミ)と、メジャー・ペンタトニック(ド レ ミ ソ ラ)。同じ5音をラから並べるとマイナー・ペンタトニック。ドのマイナー・ペンタトニックは、#207 の民謡音階と同じ並び
ex11-ペンタトニックの音: ドのメジャー → ラのマイナー(同じ5音) → ドのマイナー。それぞれ主音を低く鳴らし続ける(12平均律)
ex06-ピアノの装飾音: 低いドの上で、ミだけ → ミ♭とミを一緒に打ってミ♭をすぐ離す(クラッシュ) → 350セント。ピアノは高さを滑らせられないので、隣の鍵盤を一緒に打って、あいだの高さを感じさせる(Ethan Hein の説明では、モンクは短3度を離して、長3度を少し下げたように聞かせる)

セント ＝ 半音を100に分けた単位。12平均律の半音は100セント。純正な比 a:b は 1200×log2(b/a) セント
使い方: python s2_5_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

C4 = 261.63
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
NAME = {0: "ド", 1: "レ♭", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 6: "ソ♭", 7: "ソ", 8: "ラ♭", 9: "ラ", 10: "シ♭", 11: "シ"}
BLUE, BASE, RED = "#4a7fd6", "#9ecbff", "#d00000"


def cents(a, b):
    return 1200 * np.log2(b / a)


def keyboard(ax, n_oct, hi, h=3.0):
    for i in range(7 * n_oct + 1):
        semi = (i // 7) * 12 + WHITE[i % 7]
        ax.add_patch(Rectangle((i, 0), 1, h, facecolor=hi.get(semi, "white"), edgecolor="#333", zorder=1))
        ax.text(i + 0.5, 0.25, WN[i % 7], ha="center", fontsize=11, zorder=3, clip_on=True)
    for i in range(7 * n_oct):
        if i % 7 in (0, 1, 3, 4, 5):
            semi = (i // 7) * 12 + WHITE[i % 7] + 1
            ax.add_patch(Rectangle((i + 0.7, h * 0.4), 0.6, h * 0.6, facecolor=hi.get(semi, "#222"), edgecolor="#333", zorder=2))
            if semi in hi:
                ax.text(i + 1.0, h * 0.5, NAME[semi % 12], ha="center", fontsize=9, zorder=4)


def center(semi):
    o, s = divmod(semi, 12)
    if s in WHITE:
        return o * 7 + WHITE.index(s) + 0.5
    return o * 7 + WHITE.index(s - 1) + 1.0


def steps(ax, seq, y, col="#333"):
    for a, b in zip(seq, seq[1:]):
        xa, xb = center(a), center(b)
        ax.annotate("", xy=(xb, y), xytext=(xa, y), arrowprops=dict(arrowstyle="->", color=col, lw=1.6))
        ax.text((xa + xb) / 2, y + 0.18, f"半音{b - a}つ", ha="center", fontsize=9, color=col)


# ex01
PENTA = [0, 3, 5, 7, 10, 12]
BLUES = [0, 3, 5, 6, 7, 10, 12]
fig, axes = plt.subplots(2, 1, figsize=(9, 6.4))
for ax, (title, sc, add) in zip(axes, [
        ("マイナー・ペンタトニック(5音)  ド ミ♭ ファ ソ シ♭", PENTA, set()),
        ("ブルース・スケール(6音)  ペンタトニックに ソ♭(赤)を足す", BLUES, {6})]):
    keyboard(ax, 1, {s: (RED if s in add else BASE) for s in sc})
    steps(ax, sc, 3.35)
    ax.set_title(title, fontsize=12, loc="left")
    ax.set_xlim(-0.2, 8.2)
    ax.set_ylim(-0.1, 4.0)
    ax.axis("off")
fig.text(0.5, 0.01, "主音をドにそろえた(Cross Road Blues の実際の調はロ)。鍵盤は12平均律", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex01-ペンタトニックとブルース・スケール.png", dpi=120)
plt.close(fig)

# ex02: セントの目盛り。3行(3度、5度、7度)
ROWS = [
    ("3度", 200, 450, [(300, "ミ♭"), (400, "ミ")],
     [(cents(6, 7), "7:6\n267"), (cents(5, 6), "6:5\n316"), (350, "350"), (cents(4, 5), "5:4\n386")], (267, 350)),
    ("5度", 500, 750, [(600, "ソ♭"), (700, "ソ")], [(cents(8, 11), "11:8\n551"), (cents(5, 7), "7:5\n583")], None),
    ("7度", 900, 1150, [(1000, "シ♭"), (1100, "シ")], [(cents(4, 7), "7:4\n969"), (cents(5, 9), "9:5\n1018")], None),
]
fig, axes = plt.subplots(3, 1, figsize=(9, 7))
for ax, (lab, lo, hi_, piano, blue, band) in zip(axes, ROWS):
    ax.plot([lo, hi_], [0, 0], color="#888", lw=1)
    for c in range(lo, hi_ + 1, 50):
        ax.plot([c, c], [-0.06, 0.06], color="#aaa", lw=1)
    if band:
        ax.add_patch(Rectangle((band[0], -0.22), band[1] - band[0], 0.12, color=BLUE, alpha=0.18))
        ax.text((band[0] + band[1]) / 2, -0.34, "下げた3度として報告される幅", ha="center", fontsize=9, color=BLUE)
    for c, n in piano:
        ax.plot(c, 0, "s", color="#222", ms=11)
        ax.text(c, 0.16, f"{n}\n{c}", ha="center", fontsize=10)
    for c, n in blue:
        col = "#2a9d3a" if n.startswith("5:4") else BLUE  # 5:4 は純正な長3度(ブルーノートではない)
        ax.plot(c, 0, "o", color=col, ms=10)
        ax.text(c, -0.2 if band is None else 0.42, n, ha="center", va="top" if band is None else "bottom", fontsize=9, color=col)
    ax.set_title(f"{lab}(ドからのセント)", fontsize=11, loc="left")
    ax.set_xlim(lo - 10, hi_ + 10)
    ax.set_ylim(-0.5, 0.75)
    ax.axis("off")
fig.text(0.5, 0.01, "黒の四角 ＝ ピアノ(12平均律)の音   青の丸 ＝ ブルーノートとして報告されている高さ   緑 ＝ 純正な長3度", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex02-ブルーノートの高さ.png", dpi=120)
plt.close(fig)


# 音
def tone(freq, sec, amp=1.0):
    """freq は数、または (始め, 終わり)。終わりを渡すと、音を滑らせる(ギターのチョーキング)。"""
    n = int(RATE * sec)
    t = np.arange(n) / RATE
    if isinstance(freq, tuple):
        f = freq[0] * (freq[1] / freq[0]) ** np.clip((t - 0.15) / max(sec - 0.4, 0.1), 0, 1)
    else:
        f = np.full(n, float(freq))
    ph = 2 * np.pi * np.cumsum(f) / RATE
    y = sum(a * np.sin(k * ph) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08)


def with_drone(mel, lead=1.0):
    n = len(mel) + int(RATE * (lead + 1.0))
    y = tone(C4 / 2, n / RATE, 0.3)
    i = int(RATE * lead)
    y[i:i + len(mel)] += mel
    return y


def write(name, y):
    w = f"{out}/{name}.wav"
    _save(w, y, 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


hz = lambda c: C4 * 2 ** (c / 1200)
gap = np.zeros(int(RATE * 0.35))

# ex03
seq = BLUES + BLUES[-2::-1]
write("ex03-ブルース・スケールの音", with_drone(np.concatenate([tone(hz(s * 100), 0.9 if i in (6, len(seq) - 1) else 0.45) for i, s in enumerate(seq)])))

# ex04: 3度
parts = []
for c in (300, cents(5, 6), 350, cents(4, 5), 400):
    parts += [tone(hz(c), 1.3), gap]
parts += [np.zeros(RATE // 2), tone((hz(300), hz(400)), 2.2)]
write("ex04-3度を比べる音", with_drone(np.concatenate(parts)))

# ex05: 7度
parts = []
for c in (cents(4, 7), 1000, cents(5, 9)):
    parts += [tone(hz(c), 1.4), gap]
write("ex05-7度を比べる音", with_drone(np.concatenate(parts)))

# ex06: クラッシュ。ピアノの音に近づけるため、音を減衰させる
def piano(c, sec, amp=1.0):
    y = tone(hz(c), sec, amp)
    return y * np.exp(-np.arange(len(y)) / RATE * 1.6)


def crush(keep, release, sec, short=0.09):
    y = piano(keep, sec)
    z = piano(release, short)
    y[:len(z)] += z
    return y


parts = []
for _ in range(2):
    parts += [piano(400, 1.3), gap, crush(400, 300, 1.3), gap, piano(350, 1.3), gap, np.zeros(RATE // 2)]
write("ex06-ピアノの装飾音", with_drone(np.concatenate(parts)))

# ex10
fig, axes = plt.subplots(3, 1, figsize=(10, 9))
for ax, (title, sc, n_oct) in zip(axes, [
        ("メジャー・ペンタトニック  ド レ ミ ソ ラ\n完全5度(半音7つ)を4回積む: ド → ソ → レ → ラ → ミ。並べ直すと、半音1つの隣り合いがない", [0, 2, 4, 7, 9, 12], 1),
        ("ラのマイナー・ペンタトニック  ラ ド レ ミ ソ\n上と同じ5音を、ラから並べたもの", [9, 12, 14, 16, 19, 21], 2),
        ("ドのマイナー・ペンタトニック  ド ミ♭ ファ ソ シ♭\n#207 で学んだ、日本の民謡音階と同じ並び", PENTA, 1)]):
    keyboard(ax, n_oct, {s: BASE for s in sc})
    steps(ax, sc, 3.35)
    ax.set_title(title, fontsize=11, loc="left")
    ax.set_xlim(-0.2, 7 * n_oct + 1.2)
    ax.set_ylim(-0.1, 4.0)
    ax.set_aspect("equal" if n_oct == 2 else "auto")
    ax.axis("off")
fig.text(0.5, 0.01, "鍵盤は12平均律", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex10-ペンタトニックの作り方.png", dpi=120)
plt.close(fig)


# ex11
def run(root, sc):
    mel = np.concatenate([tone(hz((root + s) * 100), 0.9 if i == len(sc) - 1 else 0.45) for i, s in enumerate(sc)])
    n = len(mel) + int(RATE * 1.8)
    y = tone(hz((root - 12) * 100), n / RATE, 0.3)
    y[RATE:RATE + len(mel)] += mel
    return y


write("ex11-ペンタトニックの音", np.concatenate([
    run(0, [0, 2, 4, 7, 9, 12]), gap, run(-3, [0, 3, 5, 7, 10, 12]), gap, run(0, PENTA)]))
print("ok")
