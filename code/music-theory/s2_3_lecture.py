"""段階2-3(#206)の座学: マカームとジンス。図と、主音を鳴らし続ける音で見せる。

トルコの理論(アレル・エズギ・ウズディレク)は、1オクターブを53の等しい幅(コマ)に分ける。1コマ ＝ 1200/53 ≒ 22.6セント。
全音 9コマ、半音にあたる幅は 4コマ(バキイェ)と 5コマ(キュチュク・ミュジェンネプ)、8コマ(ビュユク・ミュジェンネプ)、12コマ(アルトゥク・イキリ)。
完全4度(ド→ファ)は 22コマ。アラブの記譜は、1オクターブを24に分ける(1つ ＝ 50セント、四分音)。

ex01-完全4度の分け方: ド→ファ(完全4度)を、12分割(半音5つ)、24分割(四分音10)、53分割(22コマ)で分けた目盛り
ex02-2つのジンス: ラストのジンス(9・8・5コマ)と、ヒジャーズのジンス(5・12・5コマ)を、ドから置いた図
ex03-2つのジンスの音: 低いドを鳴らし続けて、ド レ ミ ファ(12分割) → ラストのジンス(53分割) → ヒジャーズのジンス(53分割)
ex04-マカームヒジャーズ: ラ(デュギャーフ)にヒジャーズのジンス、レ(ネヴァー)にラストの5音を重ねた音の並び
ex05-マカームヒジャーズの音: 低いラを鳴らし続けて、上がって下がる
ex06-24分割と53分割: ヒジャーズのジンスを、24分割(2・6・2 四分音 ＝ 100・300・100セント) → 53分割(5・12・5 コマ ≒ 113・272・113セント)で

使い方: python s2_3_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import write_events

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

KOMA = 1200 / 53
C4 = 261.63
RED, BLUE, GREEN, PURPLE = "#d00000", "#1f5fbf", "#2a8a3a", "#7a3db8"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{out}/{name}.png", dpi=120)
    plt.close(fig)


def mp3(name):
    w = f"{out}/{name}.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


def hz(base, cents):
    return base * 2 ** (cents / 1200)


# ex01: 完全4度の目盛り
fig, ax = plt.subplots(figsize=(13, 5.2))
rows = [("12分割(半音)\n5つ", 5, 100, "#444"), ("24分割(四分音)\n10", 10, 50, BLUE), ("53分割(コマ)\n22", 22, 1200 / 53, RED)]
W = 498  # 完全4度 ≒ 498セント
for r, (lab, n, step, col) in enumerate(rows):
    y = 2 - r
    ax.plot([0, W], [y, y], color=col, lw=2)
    for k in range(n + 1):
        x = min(k * step, W)
        ax.plot([x, x], [y - 0.12, y + 0.12], color=col, lw=1.5)
    ax.text(-15, y, lab, ha="right", va="center", fontsize=12, color=col)
ax.text(0, 2.45, "ド", ha="center", fontsize=13)
ax.text(W, 2.45, "ファ", ha="center", fontsize=13)
ax.text(W / 2, -0.75, "同じ完全4度(ド→ファ)を、12、24、53の等しい幅で分けた目盛り。53分割の1コマは約22.6セント(半音の約4分の1弱)",
        ha="center", fontsize=11)
ax.set_xlim(-150, W + 20)
ax.set_ylim(-1.0, 2.8)
ax.axis("off")
ax.set_title("1オクターブを何個に分けるか: 12分割(ピアノ)、24分割(アラブの記譜)、53分割(トルコの理論)", loc="left", fontsize=12)
save(fig, "ex01-完全4度の分け方")

# ex02: 2つのジンス(ドから)。幅をコマで描く
RAST = [9, 8, 5]
HIJAZ = [5, 12, 5]
fig, ax = plt.subplots(figsize=(13, 5.6))
for r, (name, steps, col, notes) in enumerate([
    ("ラストのジンス", RAST, GREEN, ["ド", "レ", "ミ\n(少し低い)", "ファ"]),
    ("ヒジャーズのジンス", HIJAZ, PURPLE, ["ド", "レ♭\n(少し高い)", "ミ\n(少し低い)", "ファ"]),
]):
    y = 2.6 - r * 2.2
    x = 0
    ax.text(-1, y + 0.35, name, ha="right", va="center", fontsize=13, color=col)
    for i, s in enumerate(steps):
        ax.add_patch(Rectangle((x, y), s, 0.7, facecolor=col, alpha=0.18 + 0.12 * (i % 2), edgecolor=col))
        ax.text(x + s / 2, y + 0.35, f"{s}コマ\n(約{round(s * KOMA)}セント)", ha="center", va="center", fontsize=10)
        x += s
    pos = [0] + [sum(steps[:i + 1]) for i in range(3)]
    for p, n in zip(pos, notes):
        ax.plot([p, p], [y - 0.1, y + 0.8], color="#333", lw=1)
        ax.text(p, y - 0.25, n, ha="center", va="top", fontsize=11)
ax.text(11, -1.55, "どちらも、ドからファまで(完全4度＝22コマ)の4つの音。間の幅の並べ方が違う。12分割の半音は100セント、全音は200セント",
        ha="center", fontsize=11)
ax.set_xlim(-9, 23)
ax.set_ylim(-1.9, 3.6)
ax.axis("off")
ax.set_title("ジンス(4つの音のまとまり)の例: ラストとヒジャーズ(トルコの53分割の幅、ジンスの最初の音をドに置いたとき)", loc="left", fontsize=12)
save(fig, "ex02-2つのジンス")


# 音: 主音を低く鳴らし続ける
def melody_with_drone(name, phrases, base, gap=1.0, note=0.6, last=1.2):
    ev, t = [], 0.0
    for cents_list in phrases:
        start = t
        for i, c in enumerate(cents_list):
            d = last if i == len(cents_list) - 1 else note
            ev.append((t, hz(base, c), d, 1.0))
            t += d
        ev.append((start, base / 2, t - start, 0.5))
        t += gap
    write_events(f"{out}/{name}.wav", ev)
    mp3(name)


def updown(steps):
    up = [0]
    for s in steps:
        up.append(up[-1] + s * KOMA)
    return up + up[-2::-1]


melody_with_drone("ex03-2つのジンスの音", [[0, 200, 400, 500, 400, 200, 0], updown(RAST), updown(HIJAZ)], C4)

# ex04: マカーム・ヒジャーズ。ラ(デュギャーフ)から: ヒジャーズのジンス 5・12・5、ネヴァー(レ)からラストの5音 9・8・5・9
HICAZ_MAKAM = HIJAZ + [9, 8, 5, 9]
A3 = 220.0
NAMES = ["ラ\nデュギャーフ\n(主音)", "シ♭\n(少し高い)", "ド♯\n(少し低い)", "レ\nネヴァー", "ミ", "ファ♯\n(少し低い)", "ソ", "ラ"]
fig, ax = plt.subplots(figsize=(13.5, 5.2))
x, y = 0, 1.2
for i, s in enumerate(HICAZ_MAKAM):
    col = PURPLE if i < 3 else GREEN
    ax.add_patch(Rectangle((x, y), s, 0.8, facecolor=col, alpha=0.2 + 0.12 * (i % 2), edgecolor=col))
    ax.text(x + s / 2, y + 0.4, f"{s}", ha="center", va="center", fontsize=12)
    x += s
pos = [0]
for s in HICAZ_MAKAM:
    pos.append(pos[-1] + s)
for p, n in zip(pos, NAMES):
    ax.plot([p, p], [y - 0.1, y + 0.9], color="#333", lw=1)
    ax.text(p, y - 0.2, n, ha="center", va="top", fontsize=10)
ax.text(11, 2.25, "ヒジャーズのジンス(5・12・5)", ha="center", color=PURPLE, fontsize=12)
ax.text(22 + 15.5, 2.25, "ラストの5音(9・8・5・9)", ha="center", color=GREEN, fontsize=12)
ax.text(26.5, -1.5, "数字は、隣の音との幅(コマ)。合計53コマで1オクターブ。少し高い・少し低いは、ピアノとの差が10セント以上の音", ha="center", fontsize=11)
ax.set_xlim(-3, 56)
ax.set_ylim(-1.9, 2.7)
ax.axis("off")
ax.set_title("マカーム・ヒジャーズの音の並び(トルコの理論、主音ラ)", loc="left", fontsize=12)
save(fig, "ex04-マカームヒジャーズ")

melody_with_drone("ex05-マカームヒジャーズの音", [updown(HICAZ_MAKAM)], A3)

# ex06: ヒジャーズのジンスを24分割と53分割で
melody_with_drone("ex06-24分割と53分割", [[0, 100, 400, 500, 400, 100, 0], updown(HIJAZ)], C4)
print("ok")
