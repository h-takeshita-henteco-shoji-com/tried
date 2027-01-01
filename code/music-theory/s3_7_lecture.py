"""段階3-7(#216)の座学: ポリリズム(まとめ方の違う刻みを、同時に鳴らすこと)。

ex00-全体図: 段階3の中の位置と、今回の中身
ex01-3対2 / ex02-3対2の音: 2つに分ける刻み → 3つに分ける刻み → 同時に鳴らす
ex03-同時と交互 / ex04-同時と交互の音: 2つの分け方を順番に(3+3+2+2+2) → 同時に
ex05-6対4 / ex06-6対4の音: 足の4拍 → 手拍子の6つ → 同時に
ex07-ベルの型 / ex08-ベルの型の音: ベルだけ → 足の4拍と → 手拍子の6つと
ex09-重ねた合奏 / ex10-重ねた合奏の音: 足 → ベル → ガラガラ → 高い太鼓 → 手拍子、の順に足す
ex11-ベルとクラーベ / ex12-ベルとクラーベの音: ベルの7打 → 2打を抜いた5打 → 16の刻みに置き直したソン・クラーベ
ex13-リズムと高さ / ex14-リズムと高さの音: 3対2のリズムを速くしていくと、完全5度(ドとソ)になる
1刻みは0.2秒(12の刻みで2.4秒。拍は1分に100)。ex02、ex04 は、6つの刻みで1.8秒。音は合成(ewe.py、tabla.py)
使い方: python s3_7_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from matplotlib.patches import Rectangle

from drums import Track
from ewe import BELL, BELL_LOW, CLAVE, FOOT, HIGH3, KAGAN, LOW2, RATTLE_D, RATTLE_U
from s3_7_lecture_parts import BELL7, FOUR, KAG, RUP, SIX
from stage3_overview import DARK, RED, finish, plt, start
from tabla import CLAP
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, PURPLE = "#e08a00", "#2f8f4e", "#7a4fb0"
SON12, SON16 = (0, 2, 4, 7, 9), (0, 3, 6, 10, 12)


def canvas(w, h):
    return plt.subplots(figsize=(w, h))


def save(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def cell(ax, x, y, w, h, c, text="", tc="white", fs=12):
    ax.add_patch(Rectangle((x + 0.03, y), w - 0.06, h, facecolor=c, edgecolor="#bbb" if c == "white" else c))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs)


def grid(ax, y, hits, n, c, label, u=1.0, x0=0.0, h=0.62, marks=None, fs=12.5, tc="white"):
    """n 個の升目。打つ所を塗る"""
    for i in range(n):
        on = i in hits
        cell(ax, x0 + i * u, y, u, h, (c(i) if callable(c) else c) if on else "white", (marks or {}).get(i, "") if on else "", tc=tc(i) if callable(tc) else tc, fs=11.5)
    ax.text(x0 - 0.2, y + h / 2, label, ha="right", va="center", fontsize=fs, linespacing=1.3)


def nums(ax, y, n, u=1.0, x0=0.0, hl=()):
    for i in range(n):
        ax.text(x0 + (i + 0.5) * u, y, str(i + 1), ha="center", va="center", fontsize=11.5, color=RED if i in hl else "#666", fontweight="bold" if i in hl else None)


# ---- ex00 ----
fig, ax = start("ポリリズム", "今回　同じ長さを、2つに分ける刻みと、3つに分ける刻みを、同時に鳴らす")
L, W = 3.6, 11.6
for y, n, c, t in ((2.75, 2, DARK, "2つに分ける"), (1.75, 3, ORANGE, "3つに分ける")):
    for k in range(2):
        for i in range(n):
            w = W / 2 / n
            cell(ax, L + k * W / 2 + i * w, y, w, 0.7, c, str(i + 1), fs=13)
    ax.text(L - 0.25, y + 0.35, t, ha="right", va="center", fontsize=13)
for k in range(3):
    ax.plot([L + k * W / 2] * 2, [1.55, 3.65], color=RED, lw=2)
    ax.text(L + k * W / 2, 3.8, "そろう", ha="center", fontsize=11.5, color=RED)
ax.text(L, 0.95, "頭だけがそろい、途中は、ずれて鳴る。この重ね方を、3対2(さんたいに)と呼ぶ", fontsize=13, va="center")
ax.text(L, 0.4, "ガーナのエウェの人々の音楽では、この3対2が、リズムの土台になる", fontsize=13, va="center")
finish(fig, ax, out)

# ---- ex01 ----
fig, ax = canvas(13, 5.9)
nums(ax, 5.15, 6)
ax.text(-0.2, 5.15, "目盛り", ha="right", va="center", fontsize=12.5)
for y, n, c, t in ((4.0, 2, DARK, "2つに分ける\n(低い太鼓)"), (2.95, 3, ORANGE, "3つに分ける\n(高い太鼓)")):
    w = 6 / n
    for i in range(n):
        ax.add_patch(Rectangle((i * w + 0.03, y), w - 0.06, 0.75, facecolor=c, alpha=0.28, edgecolor=c))
        ax.add_patch(Rectangle((i * w + 0.03, y), 0.94, 0.75, facecolor=c))
        ax.text(i * w + 0.5, y + 0.37, str(i + 1), ha="center", va="center", color="white", fontsize=14)
        ax.text(i * w + 1.15, y + 0.37, f"{6 // n}目盛りごと", va="center", fontsize=11, color="#333")
    ax.text(-0.2, y + 0.37, t, ha="right", va="center", fontsize=12.5, linespacing=1.3)
for i, (c, t) in {0: (RED, "両方"), 2: (ORANGE, "3の2つ目"), 3: (DARK, "2の2つ目"), 4: (ORANGE, "3の3つ目")}.items():
    cell(ax, i, 1.75, 1, 0.75, c, t, fs=11)
    ax.text(i + 0.5, 1.4, {0: "クプラ", 2: "カ", 3: "トゥ", 4: "カ"}[i], ha="center", va="center", fontsize=14, color=c, fontweight="bold")
for i in (1, 5):
    cell(ax, i, 1.75, 1, 0.75, "white")
ax.text(-0.2, 2.12, "重ねた形", ha="right", va="center", fontsize=12.5)
ax.text(-0.2, 1.4, "口で唱える音", ha="right", va="center", fontsize=12.5)
ax.text(0, 0.7, "6つの目盛りで数えると、音の間隔は 2・1・1・2 になる。両方が同時に鳴るのは、頭の1か所だけ", fontsize=12.5)
save(fig, ax, (-2.2, 7.1), (0.4, 5.5), "ex01-3対2")

# ---- ex03 ----
fig, ax = canvas(14, 6.0)
ax.text(0, 5.7, "順番に鳴らす　前半は2つ、後半は3つに分ける(ヘミオラ)", fontsize=13, fontweight="bold")
nums(ax, 5.2, 12)
for a, w, c in ((0, 3, DARK), (3, 3, DARK), (6, 2, ORANGE), (8, 2, ORANGE), (10, 2, ORANGE)):
    cell(ax, a, 4.2, w, 0.7, c, f"{w}刻み", fs=13)
ax.text(-0.2, 4.55, "1つの旋律", ha="right", va="center", fontsize=12.5)
ax.text(0, 3.2, "同時に鳴らす　ずっと、2つと3つの両方に分ける(3対2のポリリズム)", fontsize=13, fontweight="bold")
nums(ax, 2.7, 12)
for y, w, c, t in ((1.75, 3, DARK, "1つ目の声部"), (0.85, 2, ORANGE, "2つ目の声部")):
    for i in range(12 // w):
        cell(ax, i * w, y, w, 0.7, c, f"{w}刻み", fs=13)
    ax.text(-0.2, y + 0.35, t, ha="right", va="center", fontsize=12.5)
save(fig, ax, (-2.0, 12.1), (0.6, 6.1), "ex03-同時と交互")

# ---- ex05 ----
fig, ax = canvas(14, 5.0)
nums(ax, 4.45, 12, hl=FOUR)
ax.text(-0.2, 4.45, "12の目盛り", ha="right", va="center", fontsize=12.5)
grid(ax, 3.35, FOUR, 12, DARK, "踊る人の足(4つ)\n基準になる拍", marks={p: f"{k + 1}拍目" for k, p in enumerate(FOUR)}, h=0.75)
grid(ax, 2.3, SIX, 12, ORANGE, "手拍子(6つ)\n足に重ねる刻み", marks={p: str(k + 1) for k, p in enumerate(SIX)}, h=0.75)
for p in (0, 6):
    ax.add_patch(Rectangle((p, 2.2), 1, 2.0, fill=False, edgecolor=RED, lw=2.5))
    ax.text(p + 0.5, 1.9, "そろう", ha="center", va="center", fontsize=12, color=RED)
for p in (3, 9):
    ax.text(p + 0.5, 1.9, "足だけ", ha="center", va="center", fontsize=12, color=DARK)
ax.text(0, 1.2, "1拍目から3拍目の前までが、3対2を1回。12の目盛りの中で、それを2回くり返す", fontsize=12.5)
save(fig, ax, (-2.5, 12.1), (0.9, 4.8), "ex05-6対4")

# ---- ex07 ----
fig, ax = canvas(14, 6.2)
nums(ax, 5.75, 12)
grid(ax, 4.75, BELL7, 12, GREEN, "ベル(7打)", marks={p: str(k + 1) for k, p in enumerate(BELL7)}, h=0.75)
iv = [2, 2, 1, 2, 2, 2, 1]
for p, w in zip(BELL7, iv):
    ax.annotate("", (p + 0.04, 4.5), (p + w - 0.04, 4.5), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax.text(p + w / 2, 4.2, str(w), ha="center", va="center", fontsize=12.5, color=GREEN)
ax.text(-0.2, 4.35, "次の打までの目盛り", ha="right", va="center", fontsize=12)
grid(ax, 3.05, FOUR, 12, lambda i: DARK if i in BELL7 else "#b9cdf0", "足の4拍", marks={0: "重なる", 9: "重なる", 3: "足だけ", 6: "足だけ"}, tc=lambda i: "white" if i in BELL7 else "#333")
ax.text(0, 2.72, "足の4拍と重なるのは、ベルの1打目と6打目だけ。残りの5打は、足の間に落ちる", fontsize=12, va="center")
grid(ax, 1.6, SIX, 12, lambda i: ORANGE if i in BELL7 else "#f5d9ae", "手拍子の6つ", marks={0: "重なる", 2: "重なる", 4: "重なる", 6: "手だけ", 8: "手だけ", 10: "手だけ"}, tc=lambda i: "white" if i in BELL7 else "#333")
ax.text(0, 1.27, "手拍子の6つとは、初めの3打が重なる。4打目からは、ちょうど手拍子の間に落ちる", fontsize=12, va="center")
save(fig, ax, (-2.3, 12.1), (0.95, 6.1), "ex07-ベルの型")

# ---- ex09 ----
fig, ax = canvas(14, 6.0)
nums(ax, 5.65, 12, hl=FOUR)
for p in FOUR:
    ax.add_patch(Rectangle((p, 0.75), 1, 4.6, facecolor="#eef3fb", edgecolor="none", zorder=0))
rows = (("ベル", BELL7, GREEN, None), ("ガラガラ", tuple(sorted(BELL7 + RUP)), lambda i: PURPLE if i in BELL7 else "#c9b6e3", {**{p: "下" for p in BELL7}, **{p: "上" for p in RUP}}), ("高い太鼓", KAG, "#b5453c", None), ("手拍子", SIX, ORANGE, None), ("足の4拍\n(低い音)", FOUR, DARK, None))
for k, (t, hits, c, m) in enumerate(rows):
    grid(ax, 4.6 - k * 0.92, hits, 12, c, t, marks=m, h=0.7, tc=lambda i: "#333" if i in RUP else "white")
ax.text(0, 0.3, "どのパートも、同じ12の目盛りの上で、短い型をくり返す。うすい青は、足で踏む拍の場所", fontsize=12.5, va="center")
save(fig, ax, (-2.0, 12.1), (0.0, 6.0), "ex09-重ねた合奏")

# ---- ex11 ----
fig, ax = canvas(14, 7.0)
U = 1.0
ax.text(0, 6.75, "ベルの標準の型　1拍は3目盛り(1周で12目盛り)", fontsize=13, fontweight="bold")
grid(ax, 5.8, BELL7, 12, lambda i: GREEN if i in SON12 else "#b7d9c2", "7打", U, h=0.65, marks={p: str(p % 3 + 1) for p in BELL7}, tc=lambda i: "white" if i in SON12 else "#333")
ax.text(0, 5.2, "うすい2打(6番と12番の目盛り)を抜く", fontsize=12.5, color="#444", va="center")
grid(ax, 4.2, SON12, 12, GREEN, "5打", U, h=0.65, marks={p: str(p % 3 + 1) for p in SON12})
ax.text(0, 3.6, "1拍を4目盛りに変える(1周で16目盛り)。1拍の中の2つ目の音は3つ目へ、3つ目の音は4つ目へ移す", fontsize=12.5, color="#444", va="center")
grid(ax, 2.6, SON16, 16, lambda i: RED if i < 8 else "#c96a5a", "ソン・クラーベ", 12 / 16, h=0.65, marks={p: str(p % 4 + 1) for p in SON16})
for p in range(4):
    for y in (5.8, 4.2, 2.6):
        ax.plot([p * 3] * 2, [y - 0.12, y + 0.77], color="#222", lw=2)
    ax.text(p * 3 + 0.05, 2.1, f"{p + 1}拍目", fontsize=11.5, color=DARK, va="center")
ax.annotate("", (0.05, 1.6), (5.95, 1.6), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
ax.text(3, 1.25, "3打の側。初めの8目盛りは 3+3+2(トレシージョ)", ha="center", va="center", fontsize=12, color=RED)
ax.annotate("", (6.05, 1.6), (11.95, 1.6), arrowprops=dict(arrowstyle="<->", color="#c96a5a", lw=1.6))
ax.text(-0.2, 1.9, "数字は、1拍の中の\n何番目の目盛りか", ha="right", va="center", fontsize=10.5, color="#444", linespacing=1.3)
ax.text(9, 1.25, "2打の側", ha="center", va="center", fontsize=12, color="#a84a3a")
save(fig, ax, (-2.1, 12.1), (1.0, 7.1), "ex11-ベルとクラーベ")

# ---- ex13 ----
fig, ax = canvas(13.5, 5.2)
for x0, t, u2, u3 in ((0, "ゆっくり鳴らす　3対2のリズム", "1秒に2回", "1秒に3回"), (7.6, "約131倍の速さで鳴らす　完全5度", "1秒に約262回 = ド", "1秒に約392回 = ソ")):
    ax.text(x0, 4.5, t, fontsize=13.5, fontweight="bold")
    for y, n, c, lab in ((2.9, 2, DARK, u2), (1.5, 3, ORANGE, u3)):
        ax.plot([x0, x0 + 6], [y, y], color="#999", lw=1)
        for i in range(n + 1):
            ax.plot([x0 + 6 * i / n] * 2, [y, y + 0.7], color=c, lw=6 if i < n else 2, solid_capstyle="butt", alpha=1 if i < n else 0.35)
        ax.text(x0 + 0.15, y - 0.3, lab, fontsize=12.5, color=c, va="center")
ax.text(3, 0.55, "この幅が、1秒", ha="center", fontsize=12.5)
ax.text(10.6, 0.55, "この幅が、約131分の1秒", ha="center", fontsize=12.5)
ax.annotate("", (7.35, 2.4), (6.25, 2.4), arrowprops=dict(arrowstyle="->", lw=3, color=RED))
save(fig, ax, (-0.3, 14.0), (0.2, 5.0), "ex13-リズムと高さ")


# ==== 音 ====
def put(t, at, x, hits, gain, cycles=1, n=12):
    for c in range(cycles):
        for p in hits:
            t.add(x, at + c * n + p, gain * (1.15 if p == 0 else 1))


def bell(t, at, cycles=1, gain=0.55):
    for c in range(cycles):
        for p in BELL7:
            t.add(BELL_LOW if p == 0 else BELL, at + c * 12 + p, gain)


def rattle(t, at, cycles=1):
    put(t, at, RATTLE_D, BELL7, 0.32, cycles)
    put(t, at, RATTLE_U, RUP, 0.18, cycles)


def mark(name, rows, sec):
    print("  ", name, " / ".join(f"{t} {a * sec:.1f}秒" for t, a in rows))


t = Track(200)  # 1刻み0.3秒
put(t, 0, LOW2, (0, 3), 0.8, 4, 6)
put(t, 26, HIGH3, (0, 2, 4), 0.6, 4, 6)
put(t, 52, LOW2, (0, 3), 0.8, 8, 6)
put(t, 52, HIGH3, (0, 2, 4), 0.6, 8, 6)
t.add(LOW2, 100, 0.8), t.add(HIGH3, 100, 0.6)
mark("ex02", (("2つ", 0), ("3つ", 26), ("同時", 52)), t.beat)
t.save(f"{out}/ex02-3対2の音.wav")

t = Track(300)
for c in range(4):
    for p in (0, 3, 6, 8, 10):
        t.add(LOW2 if p < 6 else HIGH3, c * 12 + p, 0.75)
t.add(LOW2, 48, 0.8)
put(t, 54, LOW2, (0, 3), 0.8, 8, 6)
put(t, 54, HIGH3, (0, 2, 4), 0.6, 8, 6)
t.add(LOW2, 102, 0.8), t.add(HIGH3, 102, 0.6)
mark("ex04", (("順番に", 0), ("同時に", 54)), t.beat)
t.save(f"{out}/ex04-同時と交互の音.wav")

t = Track(300)
put(t, 0, FOOT, FOUR, 0.9, 2)
put(t, 27, CLAP, SIX, 0.5, 2)
put(t, 54, FOOT, FOUR, 0.9, 6)
put(t, 78, CLAP, SIX, 0.5, 4)
t.add(FOOT, 126, 0.9), t.add(CLAP, 126, 0.5)
mark("ex06", (("足", 0), ("手", 27), ("足だけ", 54), ("足と手", 78)), t.beat)
t.save(f"{out}/ex06-6対4の音.wav")

t = Track(300)
bell(t, 0, 2)
t.add(BELL_LOW, 24, 0.55)
bell(t, 30, 4)
put(t, 30, FOOT, FOUR, 0.9, 4)
t.add(BELL_LOW, 78, 0.55), t.add(FOOT, 78, 0.9)
bell(t, 84, 4)
put(t, 84, CLAP, SIX, 0.5, 4)
t.add(BELL_LOW, 132, 0.55), t.add(CLAP, 132, 0.5)
mark("ex08", (("ベル", 0), ("足と", 30), ("手と", 84)), t.beat)
t.save(f"{out}/ex08-ベルの型の音.wav")

t = Track(300)
put(t, 0, FOOT, FOUR, 0.9, 14)
bell(t, 24, 12)
rattle(t, 48, 10)
put(t, 72, KAGAN, KAG, 0.33, 8)
put(t, 96, CLAP, SIX, 0.45, 6)
t.add(FOOT, 168, 0.9), t.add(BELL_LOW, 168, 0.55), t.add(RATTLE_D, 168, 0.32), t.add(CLAP, 168, 0.45)
mark("ex10", (("足", 0), ("ベル", 24), ("ガラガラ", 48), ("高い太鼓", 72), ("手拍子", 96)), t.beat)
t.save(f"{out}/ex10-重ねた合奏の音.wav")

t = Track(100)  # ここだけ、1拍を単位にする
for k in range(36):
    t.add(FOOT, k, 0.7)
for c in range(3):
    for p in BELL7:
        t.add(BELL, c * 4 + p / 3, 0.5)
    for p in SON12:
        t.add(BELL, 12 + c * 4 + p / 3, 0.5)
    for p in SON16:
        t.add(CLAVE, 24 + c * 4 + p / 4, 0.6)
t.add(FOOT, 36, 0.7), t.add(CLAVE, 36, 0.6)
mark("ex12", (("7打", 0), ("5打", 12), ("ソン・クラーベ", 24)), t.beat)
t.save(f"{out}/ex12-ベルとクラーベの音.wav")

# 3対2を、ゆっくり3秒 → 12秒かけて速くする → 止めて3秒
HOLD = 130.81
sec = 18
tt = np.arange(int(RATE * sec)) / RATE
f = np.where(tt < 3, 1.0, np.where(tt < 15, HOLD ** ((tt - 3) / 12), HOLD))
ph = np.cumsum(f) / RATE
y = np.zeros(len(tt))
k = np.arange(int(RATE * 0.02)) / RATE
for n, c0 in ((2, 700), (3, 1100)):
    hit = np.flatnonzero(np.diff(np.floor(ph * n + 1e-9), prepend=-1) > 0)
    for h in hit:
        # 遅いうちは、高さの違う短い音で2つを聴き分ける。速くなるにつれて、幅2ミリ秒の丸い山だけにし、くり返しの速さそのものを音の高さとして残す
        slow = max(0.0, 1 - np.log(f[h]) / np.log(20))
        m = len(k)
        s = slow * np.sin(2 * np.pi * c0 * k) * np.exp(-k * 250)
        w = int(RATE * 0.002)
        s[:w] += (0.5 + 0.5 * (1 - slow)) * np.sin(np.pi * np.arange(w) / w) ** 2
        y[h:h + m] += s[:len(y) - h]
y -= np.convolve(y, np.ones(2205) / 2205, "same")  # 音にならない、ゆっくりした揺れを除く
y *= np.minimum(1, (sec - tt) / 0.3)
wav = f"{out}/ex14-リズムと高さの音.wav"
_save(wav, y, 0.35)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
tail = y[int(RATE * 15.5):int(RATE * 17.5)]
sp = np.abs(np.fft.rfft(tail * np.hanning(len(tail))))
fr = np.fft.rfftfreq(len(tail), 1 / RATE)
print("  ex14 終わりの音の強い周波数:", [round(float(fr[i]), 1) for i in np.argsort(sp)[::-1][:40] if sp[i] > max(sp[max(0, i - 3):i + 4]) * 0.999][:8])
