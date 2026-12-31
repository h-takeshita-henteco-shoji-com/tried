"""段階3-6(#215)の座学: ターラ(決まった拍の数で1周する、時間の数え方)。

ex00-全体図: 段階3の中の位置と、今回の中身
ex01-ティーンタールの1周 / ex02-手拍子の音: 16拍を4つに分け、1、5、13拍目で手を叩き、9拍目で手を振る(四分音符 = 120。2周と、次のサム)
ex03-4小節と1周 / ex04-4小節と1周の音: 4拍子の4小節 → ティーンタールの1周(どちらも16拍。2回ずつ)
ex05-ボル / ex06-ボルの音: ナ → ティン → ゲ → ダー → ディン(2回ずつ)
ex07-テーカー / ex08-テーカーの音: 基本の型を2周 → 低い太鼓だけを2周 → もう一度、型を2周
ex09-レヘラ / ex10-レヘラの音: 旋律だけ1周 → 旋律とテーカー1周 → 旋律と細かい変奏2周 → サム
ex11-ティハイ / ex12-ティハイの音: テーカー1周 → 5拍の句を3回くり返し、サムに着く(2回通す)
ex13-1周の長さ / ex14-1周の長さの音: 1分に240拍 → 120拍 → 60拍(1周ずつ)
音は合成(tabla.py)。変奏、旋律、句は、この回のために作ったもので、曲の引用ではない。12平均律
使い方: python s3_6_lecture.py <出力フォルダ>
"""
import sys

import numpy as np
from matplotlib.patches import Circle, Rectangle

from drums import HAT, KICK, SNARE, Track, hz
from stage3_overview import DARK, GRAY, RED, finish, plt, start
from tabla import BOL, CLAP, LOW, WAVE, reed

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, PURPLE, PINK = "#e08a00", "#2f8f4e", "#7a4fb0", "#f3b9b9"
THEKA = "ダー ディン ディン ダー ダー ディン ディン ダー ダー ティン ティン ター ター ディン ディン ダー".split()
HANDS = {0: "叩く", 4: "叩く", 8: "振る", 12: "叩く"}


def save(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def cell(ax, x, y, w, h, c, text="", tc="white", fs=12):
    ax.add_patch(Rectangle((x + 0.04, y), w - 0.08, h, facecolor=c, edgecolor=GRAY if c == "white" else c))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs)


def seccol(i):
    """サム、手拍子の区切り、カーリーの区切りの色"""
    return RED if i == 0 else GRAY if 8 <= i < 12 else DARK


# ---- ex00 ----
fig, ax = start("ターラ", "今回　16拍で1周と数え、始まりと、後半の始まりに目印を置く")
L, W = 3.3, 12.0
u = W / 16
ax.text(L - 0.25, 2.95, "4拍子\n4拍で1小節\nどの小節も同じ", ha="right", va="center", fontsize=11.5, linespacing=1.4)
ax.text(L - 0.25, 1.35, "今回\n16拍で1周\n(ティーンタール)", ha="right", va="center", fontsize=11.5, linespacing=1.4)
for i in range(16):
    cell(ax, L + u * i, 2.6, u, 0.7, DARK if i % 4 == 0 else "#a9c3ee", str(i % 4 + 1))
    cell(ax, L + u * i, 1.0, u, 0.7, seccol(i) if i % 4 == 0 else "#dddddd" if 8 <= i < 12 else "#a9c3ee", str(i + 1), "#333" if 8 <= i < 12 else "white")
for i, t in ((0, "1周の始まり(サム)"), (4, "手を叩く"), (8, "手を振る(カーリー)"), (12, "手を叩く")):
    ax.text(L + u * i + 0.05, 0.6, t, fontsize=11, color=RED if i == 0 else "#333", va="center")
ax.text(L, 3.55, "1小節", fontsize=11, color="#444")
ax.text(L, 1.95, "1周", fontsize=11, color="#444")
finish(fig, ax, out)

# ---- ex01 ---- 円と、横に開いた図
fig, ax = plt.subplots(figsize=(14, 6.6))
cx, cy, r = 3.0, 3.1, 2.35
ax.add_patch(Circle((cx, cy), r, fill=False, edgecolor="#999", lw=1.5))
for i in range(16):
    a = np.pi / 2 - 2 * np.pi * i / 16
    x, y = cx + r * np.cos(a), cy + r * np.sin(a)
    big = i % 4 == 0
    ax.add_patch(Circle((x, y), 0.34 if big else 0.22, facecolor=seccol(i) if big else "#e6e6e6" if 8 <= i < 12 else "#cddcf5", edgecolor="#777", zorder=3))
    ax.text(x, y, str(i + 1), ha="center", va="center", fontsize=13 if big else 10.5, color="white" if big and i != 8 else "#222", zorder=4)
ax.annotate("", (cx + 1.35 * np.cos(np.pi / 2 - 1.3), cy + 1.35 * np.sin(np.pi / 2 - 1.3)), (cx, cy + 1.35), arrowprops=dict(arrowstyle="->", lw=2, color="#555", connectionstyle="arc3,rad=-0.3"))
ax.text(cx, cy - 0.1, "16拍で\n1周する", ha="center", va="center", fontsize=13, linespacing=1.5)
ax.text(cx, cy + r + 0.5, "サム", ha="center", fontsize=13, color=RED, fontweight="bold")
ax.text(cx, cy - r - 0.75, "カーリー", ha="center", fontsize=13, color="#555", fontweight="bold")
x0, uu = 7.0, 0.52
for k, (name, act, note) in enumerate((("1〜4拍目", "1拍目で、手を叩く", "1拍目がサム。1周の始まりで、前の1周の終わり"), ("5〜8拍目", "5拍目で、手を叩く", ""), ("9〜12拍目", "9拍目で、手を振る(叩かない)", "この区切りがカーリー。「空」の意味"), ("13〜16拍目", "13拍目で、手を叩く", "次の1拍目(サム)へ向かう"))):
    y = 4.75 - k * 1.3
    for j in range(4):
        cell(ax, x0 + uu * j, y, uu, 0.55, seccol(k * 4) if j == 0 else "#e6e6e6" if k == 2 else "#cddcf5", str(k * 4 + j + 1), "white" if j == 0 and k != 2 else "#222")
    ax.text(x0 + uu * 4 + 0.25, y + 0.28, act, va="center", fontsize=13, fontweight="bold")
    ax.text(x0, y - 0.25, note, va="center", fontsize=11, color="#444")
save(fig, ax, (-0.2, 14.0), (-0.3, 6.3), "ex01-ティーンタールの1周")

# ---- ex03 ----
fig, ax = plt.subplots(figsize=(14, 5.4))
ax.text(0, 4.75, "4拍子の4小節　同じ形が4回並ぶ。1小節ごとに、1から数え直す", fontsize=13, fontweight="bold")
for i in range(16):
    cell(ax, i, 3.7, 1, 0.75, DARK if i % 4 == 0 else "#a9c3ee", str(i % 4 + 1))
for b in range(4):
    ax.text(b * 4 + 0.05, 3.42, f"{b + 1}小節目", fontsize=11, va="center", color="#444")
ax.text(0, 2.45, "ティーンタールの1周　サムとカーリーの場所が決まっている。16拍そろって、1つの形になる", fontsize=13, fontweight="bold")
for i in range(16):
    cell(ax, i, 1.4, 1, 0.75, seccol(i) if i % 4 == 0 else "#e6e6e6" if 8 <= i < 12 else "#cddcf5", str(i + 1), "white" if i % 4 == 0 and i != 8 else "#222")
for i, t in ((0, "サム。1周の始まり。手を叩く"), (4, "手を叩く"), (8, "カーリー。後半の始まり。手を振る"), (12, "手を叩く")):
    ax.text(i + 0.05, 1.1, t, fontsize=11, va="center", color="#444")
ax.annotate("", (0.4, 0.55), (15.6, 0.55), arrowprops=dict(arrowstyle="->", lw=1.8, color=RED, connectionstyle="arc3,rad=-0.04"))
ax.text(8, 0.0, "16拍目の次は、1拍目に戻る", ha="center", fontsize=12, color=RED)
save(fig, ax, (-0.2, 16.2), (-0.3, 5.2), "ex03-4小節と1周")

# ---- ex05 ----
fig, ax = plt.subplots(figsize=(13, 5.0))
heads = [("ボル\n(口で唱える音)", 0.9), ("右の、高い太鼓", 3.6), ("左の、低い太鼓", 6.6)]
for t, x in heads:
    ax.text(x, 4.75, t, ha="center", va="center", fontsize=12.5, fontweight="bold", linespacing=1.3)
for k, (n, a, b, note) in enumerate((("ナ / ター", "鳴らす", "", ""), ("ティン", "鳴らす(ナと打ち方が違う)", "", ""), ("ゲ", "", "鳴らす", ""), ("ダー", "ナを鳴らす", "ゲを鳴らす", "= ナ + ゲ"), ("ディン", "ティンを鳴らす", "ゲを鳴らす", "= ティン + ゲ"))):
    y = 3.6 - k * 0.8
    ax.text(0.9, y + 0.3, n, ha="center", va="center", fontsize=14, fontweight="bold")
    for t, x, c in ((a, 2.1, ORANGE), (b, 5.1, DARK)):
        cell(ax, x, y, 3, 0.62, c if t else "white", t or "鳴らさない", "white" if t else "#999", 12)
    ax.text(8.4, y + 0.3, note, va="center", fontsize=13)
save(fig, ax, (-0.3, 11.0), (0.2, 5.2), "ex05-ボル")

# ---- ex07 ----
fig, ax = plt.subplots(figsize=(14.5, 5.2))
for i, b in enumerate(THEKA):
    ax.text(i + 0.5, 4.35, str(i + 1), ha="center", fontsize=11.5, color="#444")
    cell(ax, i, 3.3, 1, 0.75, "#f7f7f7", b, "#111", 12.5)
    cell(ax, i, 2.25, 1, 0.6, ORANGE)
    cell(ax, i, 1.45, 1, 0.6, DARK if b in LOW else "white")
    if i in HANDS:
        cell(ax, i, 0.65, 1, 0.6, GRAY if i == 8 else RED if i == 0 else "#d98a8a", HANDS[i], "#222" if i == 8 else "white", 11.5)
for y, t in ((3.67, "唱える音(ボル)"), (2.55, "右の、高い太鼓"), (1.75, "左の、低い太鼓"), (0.95, "聴く人の手")):
    ax.text(-0.15, y, t, ha="right", va="center", fontsize=12)
for b in range(5):
    ax.plot([b * 4] * 2, [0.55, 4.2], color="#000", lw=1.6)
ax.add_patch(Rectangle((9, 1.38), 4, 0.74, fill=False, edgecolor=RED, lw=2.5, ls="--"))
ax.text(9.0, 0.28, "10〜13拍目だけ、低い太鼓が鳴らない", fontsize=12.5, color=RED, fontweight="bold")
save(fig, ax, (-2.6, 16.1), (0.0, 4.8), "ex07-テーカー")

# ---- ex09 ----
LEHRA = [0, 4, 5, 7, 9, 7, 5, 4, 5, 4, 2, 4, 2, 0, -1, -3]  # 1拍に1音。サムのドに戻る
fig, ax = plt.subplots(figsize=(14.5, 5.6))
for k in range(2):
    for i, n in enumerate(LEHRA):
        x = k * 8.2 + i * 0.5
        ax.add_patch(Rectangle((x, 3.0 + n * 0.13), 0.46, 0.2, facecolor=RED if i == 0 else GREEN))
    ax.text(k * 8.2, 4.75, f"{k + 1}周目", fontsize=13, fontweight="bold")
    ax.add_patch(Rectangle((k * 8.2 - 0.05, 2.45), 8.0, 2.1, fill=False, edgecolor="#bbb"))
    for i in range(16 if k == 0 else 64):
        w = 8.0 / (16 if k == 0 else 64)
        ax.add_patch(Rectangle((k * 8.2 + i * w, 1.3), w * 0.8, 0.6, facecolor=DARK if k == 0 else ORANGE))
ax.text(-0.25, 3.5, "旋律(レヘラ)", ha="right", va="center", fontsize=12.5)
ax.text(-0.25, 1.6, "タブラ", ha="right", va="center", fontsize=12.5)
ax.text(0, 0.85, "基本の型(テーカー)を叩く", fontsize=12)
ax.text(8.2, 0.85, "型を離れて、細かく変奏する", fontsize=12)
ax.text(0, 0.25, "旋律は、2周とも同じ。赤い音が、1拍目(サム)のド。タブラが型を離れても、旋律が周の中の場所を示す", fontsize=12)
save(fig, ax, (-2.3, 16.3), (0.0, 5.2), "ex09-レヘラ")

# ---- ex11 ----
fig, ax = plt.subplots(figsize=(14.5, 4.6))
for i in range(17):
    ax.text(i + 0.5, 3.7, str(i + 1) if i < 16 else "1", ha="center", fontsize=12, color=RED if i in (0, 16) else "#444", fontweight="bold" if i in (0, 16) else None)
    cell(ax, i, 2.7, 1, 0.75, "#eeeeee" if i < 2 else "white")
ax.text(1, 3.08, "型の続き", ha="center", va="center", fontsize=11, color="#555")
for k, c in enumerate((DARK, GREEN, ORANGE)):
    for j, b in enumerate(("テ", "テ", "ナ", "ナ", "ダー")):
        i = 2 + k * 5 + j
        cell(ax, i, 2.7, 1, 0.75, RED if i == 16 else c, b, fs=13)
    ax.annotate("", (2 + k * 5 + 0.05, 2.45), (7 + k * 5 - 0.05, 2.45), arrowprops=dict(arrowstyle="<->", color=c, lw=1.8))
    ax.text(4.5 + k * 5, 2.1, f"{k + 1}回目(5拍)", ha="center", fontsize=12.5, color=c)
ax.text(16.5, 4.15, "サム", ha="center", fontsize=13, color=RED, fontweight="bold")
ax.text(0, 1.35, "3拍目から始めると、5拍 × 3回 = 15拍。3回目の最後の「ダー」が、次の1拍目(サム)に重なる", fontsize=12.5)
save(fig, ax, (-0.2, 17.2), (1.1, 4.5), "ex11-ティハイ")

# ---- ex13 ----
fig, ax = plt.subplots(figsize=(14, 5.6))
s = 0.5  # 1秒の幅
ax.add_patch(Rectangle((0, 0.75), 6 * s, 4.35, facecolor="#fdeedd", zorder=0))
ax.text(0.05, 5.2, "ひとまとまりに感じられるとされる長さ(5〜6秒)", fontsize=11.5, color="#a86500")
for k, (bpm, note) in enumerate(((240, ""), (120, "独奏の終わりごろの速い部分(1分に100〜130拍)"), (60, "独奏の中ほど、カーヤダー(1分に55〜65拍)"), (42, "独奏の初め、ペーシュカール(1分に40〜45拍)"))):
    sec, y = 16 * 60 / bpm, 4.2 - k * 1.05
    for q in range(4):
        ax.add_patch(Rectangle((sec / 4 * q * s + 0.02, y), sec / 4 * s - 0.04, 0.55, facecolor=[RED, DARK, GRAY, DARK][q]))
    ax.text(-0.15, y + 0.27, f"1分に{bpm}拍", ha="right", va="center", fontsize=12.5)
    ax.text(sec * s + 0.15, y + 0.27, f"{sec:.0f}秒", va="center", fontsize=13, fontweight="bold")
    ax.text(sec * s + 0.95, y + 0.27, note if k < 2 else "", va="center", fontsize=11)
    if k >= 2:
        ax.text(0, y - 0.22, note, va="center", fontsize=11)
ax.text(0, 0.2, "16拍の1周の長さ(計算)。4つの色は、4拍ずつの区切り。灰色がカーリー", fontsize=11.5)
save(fig, ax, (-2.1, 14.2), (0.0, 5.6), "ex13-1周の長さ")


# ==== 音 ====
def play(t, at, bols, step=1.0, gain=0.6, only_low=False):
    for i, b in enumerate(bols):
        if b == "-":
            continue
        x = BOL["ゲ"] if only_low else BOL[b]
        if only_low and b not in LOW:
            continue
        t.add(x, at + i * step, gain * (1.15 if i * step % 16 == 0 else 1))


def mel(t, at, gain=0.22):
    for i, n in enumerate(LEHRA):
        t.add(reed(hz(n), t.beat * 0.96), at + i, gain * (1.2 if i == 0 else 1))


S = {}


def note_time(name, k, at, beat):
    print("  ", name, k, round(at * beat, 2), "秒")


t = Track(120)
for i in range(33):
    j = i % 16
    t.add(HAT, i, 0.25)
    if j in HANDS:
        t.add(WAVE if j == 8 else CLAP, i, 0.5 if j == 8 else 0.9 if j == 0 else 0.55)
t.save(f"{out}/ex02-手拍子の音.wav")

t = Track(120)
for i in range(32):
    for h in (0, 0.5):
        t.add(HAT, i + h, 0.3 if h == 0 else 0.2)
    if i % 4 in (0, 2):
        t.add(KICK, i, 0.9)
    else:
        t.add(SNARE, i, 0.6)
note_time("ex04", "1周", 34, t.beat)
play(t, 34, THEKA * 2)
t.save(f"{out}/ex04-4小節と1周の音.wav")

t = Track(60)
for k, b in enumerate(("ナ", "ティン", "ゲ", "ダー", "ディン")):
    for j in range(2):
        t.add(BOL[b], k * 2.5 + j, 0.7)
t.save(f"{out}/ex06-ボルの音.wav")

t = Track(120)
play(t, 0, THEKA * 2 + ["ダー"])
note_time("ex08", "低い太鼓だけ", 36, t.beat)
play(t, 36, THEKA * 2 + ["ダー"], only_low=True)
note_time("ex08", "もう一度", 72, t.beat)
play(t, 72, THEKA * 2 + ["ダー"])
t.save(f"{out}/ex08-テーカーの音.wav")

VAR = ("ダー テ テ ダー テ テ ダー ダー テ テ ダー ゲ ティン ナ ター ナ " * 2 + "ター テ テ ター テ テ ター ター テ テ ダー ゲ ディン ナ ゲ ナ " * 2).split()
t = Track(120)
for k in range(4):
    mel(t, k * 16)
    note_time("ex10", f"{k + 1}周目", k * 16, t.beat)
play(t, 16, THEKA)
play(t, 32, VAR, 0.25, 0.5)
play(t, 48, VAR, 0.25, 0.5)
t.add(BOL["ダー"], 64, 0.8)
t.add(reed(hz(0), 1.5), 64, 0.26)
t.save(f"{out}/ex10-レヘラの音.wav")

t = Track(120)
for k in range(2):
    a = k * 36
    play(t, a, THEKA + THEKA[:2])
    note_time("ex12", f"{k + 1}回目のティハイ", a + 18, t.beat)
    play(t, a + 18, ["テ", "テ", "ナ", "ナ", "ダー"] * 3, 1, 0.7)
    t.add(BOL["ダー"], a + 32, 0.5)
t.save(f"{out}/ex12-ティハイの音.wav")

t, at = Track(60), 0.0
for bpm in (240, 120, 60):
    note_time("ex14", f"1分に{bpm}拍", at, 1)
    play(t, at, THEKA + ["ダー"], 60 / bpm)
    at += 17 * 60 / bpm + 1.5
t.save(f"{out}/ex14-1周の長さの音.wav")
