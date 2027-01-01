"""段階3-8(#217)の座学: 変拍子(長さの違うまとまりをつなげる拍子)。

ex00-全体図: 段階3の中の位置と、今回の中身
ex08-5拍の分け方 / ex09-5拍の分け方の音: 5拍を均等に → 3と2に分ける → 2と3に分ける → ベースと和音の伴奏(3と2)
ex10-5拍か2拍か / ex11-5拍か2拍かの音: 同じ「3と2」を、1分に160拍から520まで速くする(5つの拍 → 長短2つの拍)
ex12-ブルガリアの踊り / ex13-ブルガリアの踊りの音: 5、7、7、11、15。各4周
ex14-11の分け方 / ex15-11の分け方の音/: 11を2と3だけで分ける9通り。各4周(mp3 だけ)
ex16-2つの9 / ex17-2つの9の音: 3・3・3 → 2・2・2・3 → 「2・2・2・3」3小節と「3・3・3」1小節
音は合成。旋律や伴奏は、この回のために作ったもので、曲の引用ではない
使い方: python s3_8_lecture.py <出力フォルダ>
"""
import os
import sys

from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from ewe import FOOT, KAGAN
from stage3_overview import DARK, RED, finish, plt, start

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN = "#e08a00", "#2f8f4e"
COL = {2: DARK, 3: RED}


def save(fig, ax, xl, yl, name, dpi=140):
    ax.set_xlim(*xl), ax.set_ylim(*yl), ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def groups(ax, x, y, gs, u, h, text=True, fs=13):
    for g in gs:
        ax.add_patch(Rectangle((x + 0.03, y), g * u - 0.06, h, facecolor=COL.get(g, "#999")))
        if text:
            ax.text(x + g * u / 2, y + h / 2, str(g), ha="center", va="center", color="white", fontsize=fs, fontweight="bold")
        x += g * u


def ticks(ax, x, y, n, u, h, fs=11):
    for i in range(n):
        ax.add_patch(Rectangle((x + i * u + 0.03, y), u - 0.06, h, facecolor="#eeeeee", edgecolor="#bbb"))
        ax.text(x + (i + 0.5) * u, y + h / 2, str(i + 1), ha="center", va="center", fontsize=fs, color="#444")


def comps(n):
    """n を、2と3だけの並びに分ける全部の分け方"""
    return [()] if n == 0 else [(g, *r) for g in (2, 3) if n >= g for r in comps(n - g)]


# ---- ex00 ----
fig, ax = start("変拍子", "今回　長さの違うまとまりをつなげて、1小節を作る")
L = 4.3
for y, n, gs, t in ((3.05, 4, (2, 2), "4拍子\n同じ長さのまとまり"), (1.85, 5, (3, 2), "5拍子\n「Take Five」"), (0.65, 11, (2, 2, 3, 2, 2), "11の目盛り\nコパニツァ")):
    u = 0.98
    ax.text(L - 0.25, y + 0.35, t, ha="right", va="center", fontsize=12, linespacing=1.35)
    groups(ax, L, y, gs, u, 0.75, fs=15)
ax.text(15.6, 3.42, "青 = 2つのまとまり", ha="right", va="center", fontsize=12.5, color=DARK)
ax.text(15.6, 2.95, "赤 = 3つのまとまり", ha="right", va="center", fontsize=12.5, color=RED)
finish(fig, ax, out)

# ---- ex08 ----
fig, ax = plt.subplots(figsize=(13, 6.6))
for y, gs, t, n in ((5.0, None, "5つを、続けて数える", "1・2・3・4・5　途中に目印がない"), (2.9, (3, 2), "3と2に分ける", "1・2・3・1・2　4拍目に、もう1つの頭ができる"), (0.8, (2, 3), "2と3に分ける", "1・2・1・2・3　3拍目に、もう1つの頭ができる")):
    for bar in range(2):
        x = bar * 5.3
        if gs:
            k = 0
            for g in gs:
                for j in range(g):
                    ax.add_patch(Rectangle((x + k + 0.03, y), 0.94, 0.85, facecolor=COL[g], alpha=1 if j == 0 else 0.3))
                    ax.text(x + k + 0.5, y + 0.42, str(j + 1), ha="center", va="center", fontsize=16, color="white" if j == 0 else "#222", fontweight="bold" if j == 0 else None)
                    k += 1
        else:
            for k in range(5):
                ax.add_patch(Rectangle((x + k + 0.03, y), 0.94, 0.85, facecolor="#444" if k == 0 else "#dddddd"))
                ax.text(x + k + 0.5, y + 0.42, str(k + 1), ha="center", va="center", fontsize=16, color="white" if k == 0 else "#222", fontweight="bold" if k == 0 else None)
    ax.text(-0.25, y + 0.42, t, ha="right", va="center", fontsize=14)
    ax.text(0, y - 0.35, n, va="center", fontsize=13, color="#333")
ax.text(2.5, 6.15, "1小節目", ha="center", fontsize=12.5, color="#555"), ax.text(7.8, 6.15, "2小節目", ha="center", fontsize=12.5, color="#555")
save(fig, ax, (-3.4, 10.5), (0.1, 6.5), "ex08-5拍の分け方")

# ---- ex10 ----
fig, ax = plt.subplots(figsize=(13.5, 5.6))
ax.text(0, 5.1, "ゆっくり　1つ1つを、拍として数えられる", fontsize=14.5, fontweight="bold")
for k in range(5):
    ax.add_patch(Rectangle((k * 2 + 0.04, 3.7), 1.92, 0.9, facecolor=RED if k < 3 else DARK, alpha=1 if k in (0, 3) else 0.45))
    ax.text(k * 2 + 1, 4.15, str(k + 1), ha="center", va="center", fontsize=17, color="white", fontweight="bold")
ax.text(10.3, 4.15, "同じ長さの拍が5つ", va="center", fontsize=13.5)
ax.text(0, 2.6, "とても速く　3つと2つを、それぞれ1つの拍として数える", fontsize=14.5, fontweight="bold")
for r in range(3):
    x = r * 3.4
    for k in range(5):
        ax.add_patch(Rectangle((x + k * 0.64 + 0.02, 1.95), 0.6, 0.28, facecolor="#cccccc"))
    for a, g, t in ((0, 3, "長い"), (3, 2, "短い")):
        ax.add_patch(Rectangle((x + a * 0.64 + 0.02, 1.0), g * 0.64 - 0.04, 0.85, facecolor=COL[g]))
        ax.text(x + (a + g / 2) * 0.64, 1.42, t, ha="center", va="center", fontsize=14, color="white", fontweight="bold")
ax.text(10.3, 1.42, "長さの違う拍が2つ\n長い拍は、短い拍の1.5倍", va="center", fontsize=13.5, linespacing=1.5)
save(fig, ax, (-0.2, 14.3), (0.6, 5.5), "ex10-5拍か2拍か")

# ---- ex12 ----
DANCE = [("パイドゥシュコ", 5, (2, 3)), ("ラチェニツァ", 7, (2, 2, 3)), ("レスノト", 7, (3, 2, 2)), ("コパニツァ", 11, (2, 2, 3, 2, 2)), ("ブチミシュ", 15, (2, 2, 2, 2, 3, 2, 2))]
fig, ax = plt.subplots(figsize=(14, 6.4))
for k, (n, t, gs) in enumerate(DANCE):
    y = 5.0 - k * 1.1
    assert sum(gs) == t
    groups(ax, 0, y, gs, 0.72, 0.78, fs=16)
    ax.text(-0.25, y + 0.39, f"{n}　{t}", ha="right", va="center", fontsize=14.5)
    ax.text(t * 0.72 + 0.25, y + 0.39, f"{len(gs)}つの拍", va="center", fontsize=13, color="#444")
ax.text(0, 0.05, "赤が長い拍(3)、青が短い拍(2)。足す数が同じ7でも、長い拍の場所で、別の踊りになる", fontsize=13)
save(fig, ax, (-3.6, 12.6), (-0.2, 6.0), "ex12-ブルガリアの踊り")

# ---- ex14 ----
ALL = comps(11)
assert len(ALL) == 9
ORDER = sorted(ALL, key=lambda g: (len(g) != 5, [i for i, v in enumerate(g) if v == 3]))
fig, ax = plt.subplots(figsize=(13.5, 8.6))
for k, gs in enumerate(ORDER):
    y = 8.0 - k * 0.92
    groups(ax, 0, y, gs, 0.8, 0.66, fs=15)
    sym = gs == gs[::-1]
    ax.text(-0.25, y + 0.33, f"{k + 1}", ha="right", va="center", fontsize=14)
    ax.text(9.05, y + 0.33, ("コパニツァ。左右対称" if gs == (2, 2, 3, 2, 2) else "左右対称" if sym else ""), va="center", fontsize=13.5, color=RED if gs == (2, 2, 3, 2, 2) else "#555", fontweight="bold" if gs == (2, 2, 3, 2, 2) else None)
ax.plot([-0.5, 12.3], [8.0 - 4 * 0.92 - 0.13] * 2, color="#888", lw=1.2, ls="--")
ax.text(12.3, 8.0 + 0.33, "長い拍が1つ(5通り)", ha="right", va="center", fontsize=12.5, color="#444")
ax.text(12.3, 8.0 - 5 * 0.92 + 0.33, "長い拍が3つ(4通り)", ha="right", va="center", fontsize=12.5, color="#444")
save(fig, ax, (-0.8, 12.5), (0.3, 8.9), "ex14-11の分け方")
print("11の分け方", ORDER, "数ごとの通り数", {n: len(comps(n)) for n in range(5, 16)})

# ---- ex16 ----
fig, ax = plt.subplots(figsize=(13.5, 5.4))
ticks(ax, 0, 4.2, 9, 1, 0.55, 13)
for y, gs, t, n in ((2.9, (3, 3, 3), "ふつうの9", "同じ長さの拍が3つ"), (1.5, (2, 2, 2, 3), "トルコの9", "短い拍が3つと、長い拍が1つ")):
    groups(ax, 0, y, gs, 1, 0.9, fs=18)
    ax.text(-0.25, y + 0.45, t, ha="right", va="center", fontsize=14.5)
    ax.text(9.25, y + 0.45, n, va="center", fontsize=13)
ax.text(-0.25, 4.47, "9つの目盛り", ha="right", va="center", fontsize=13)
ax.text(0, 0.75, "「Blue Rondo à la Turk」の初めの部分は、下の形を3小節続けてから、上の形を1小節はさむ", fontsize=13)
save(fig, ax, (-2.3, 12.6), (0.4, 5.0), "ex16-2つの9")


# ==== 音 ====
def rep(t, at, gs, u, cycles, mel=None):
    """まとまりの頭を低い太鼓、間を高い太鼓で。1周の初めだけ、少し強く"""
    n = sum(gs)
    for c in range(cycles):
        p = 0
        for g in gs:
            t.add(FOOT, at + (c * n + p) * u, 1.0 if p == 0 else 0.72)
            for j in range(1, g):
                t.add(KAGAN, at + (c * n + p + j) * u, 0.24)
            p += g
    return at + cycles * n * u


U = Track(60)  # 1拍 = 1秒として、秒で置く
at, mk, b = 0.0, [], 60 / 160
mk.append(at)
for i in range(20):  # 均等。小節の頭だけ、わずかに強い
    U.add(HAT, at + i * b, 0.5 if i % 5 == 0 else 0.35)
at += 20 * b + 0.8
for gs in ((3, 2), (2, 3)):
    mk.append(round(at, 1))
    for c in range(4):
        for i in range(5):
            head = i in (0, gs[0])
            U.add(HAT, at, 0.3)
            if head:
                U.add(FOOT, at, 1.0 if i == 0 else 0.75)
            at += b
    at += 0.8
mk.append(round(at, 1))
for c in range(8):  # 伴奏。和音は、この回のために付けた(ラ短調の i と VII)
    for i, (root, ch) in {0: (-3, None), 1: (None, (9, 12, 16)), 2: (None, (9, 12, 16)), 3: (-5, None), 4: (None, (7, 11, 14))}.items():
        x = at + i * b
        U.add(HAT, x, 0.16)
        if root is not None:
            U.add(pluck(hz(root - 12), b * (1.6 if i == 0 else 0.9)), x, 0.6)
        if ch:
            for m in ch:
                U.add(pluck(hz(m - 12), b * 0.5), x, 0.2)
    at += 5 * b
U.add(pluck(hz(-15), 1.2), at, 0.6)
print("ex09", mk, round(at, 1))
U.save(f"{out}/ex09-5拍の分け方の音.wav")

U, at, mk = Track(60), 0.0, []
for bpm, c in ((160, 4), (280, 6), (400, 8), (520, 12)):
    mk.append((bpm, round(at, 1)))
    at = rep(U, at, (3, 2), 60 / bpm, c) + 0.7
print("ex11", mk, round(at, 1))
U.save(f"{out}/ex11-5拍か2拍かの音.wav")

U, at, mk = Track(60), 0.0, []
for n, t, gs in DANCE:
    mk.append((n, round(at, 1)))
    at = rep(U, at, gs, 0.15, 4) + 0.9
print("ex13", mk, round(at, 1))
U.save(f"{out}/ex13-ブルガリアの踊りの音.wav")

d = f"{out}/ex15-11の分け方の音"
os.makedirs(d, exist_ok=True)
for k, gs in enumerate(ORDER):
    U = Track(60)
    e = rep(U, 0, gs, 0.15, 4)
    U.add(FOOT, e, 1.0)
    f = f"{d}/{k + 1}-{'と'.join(map(str, gs))}.wav"
    U.save(f)
    os.remove(f)

U, at, mk = Track(60), 0.0, []
for seq in (((3, 3, 3),) * 4, ((2, 2, 2, 3),) * 4, ((2, 2, 2, 3),) * 3 + ((3, 3, 3),), ((2, 2, 2, 3),) * 3 + ((3, 3, 3),)):
    mk.append(round(at, 1))
    for gs in seq:
        at = rep(U, at, gs, 0.16, 1)
    if len(mk) < 3:
        at += 0.9
U.add(FOOT, at, 1.0)
print("ex17", mk, round(at, 1))
U.save(f"{out}/ex17-2つの9の音.wav")
