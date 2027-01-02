"""段階3-9(#218)の座学: 拍のない時間。

ex00-全体図: 段階3の中の位置と、今回の中身
ex01-拍のある形とない形 / ex02-…の音: 同じ高さの並びを、1拍1秒の拍に合わせる → 音の長さと休みを、拍に合わせずに決める
ex03-1つの音の中の変化 / ex04-…の音: 高さも強さも変えない音 → 低めから入って強くなり、低めに戻って消える音
ex05-同じ題名の4つの録音: 山口五郎の4つの録音の長さと、1969年の録音で吹いている段(Simon 2017 の図2)
ex06-自由な所と型のくり返し / ex07-…の音: 長い音 → だんだん速くなる型 → 間 → 長い音
ex08-間の長さ / ex09-…の音: 間だけを 0.3、1.2、2.4、5秒に変える
ex10-間の手前の音 / ex11-…の音: 間はどちらも2.4秒。手前の音だけを変える
ex12-序破急の速さ / ex13-…の音: 同じ間隔 → 途中で急に速く → 少しずつ速く(間隔を0.86倍ずつ)
ex14-序破急の入れ子、ex15-世界の拍のない音楽
旋律は、この回のために作った(レ ミ♭ ソ ラ シ♭)。「鶴の巣籠」の旋律は写していない。音は合成(shaku.py、ewe.py の木の棒)
使い方: python s3_9_lecture.py <出力フォルダ>
"""
import sys

import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

from ewe import CLAVE
from shaku import blow, save
from stage3_overview import DARK, RED, finish, plt, start

out = sys.argv[1] if len(sys.argv) > 1 else "out"
GREEN, ORANGE, GRAY, PURPLE = "#2f8f4e", "#e08a00", "#8a8a8a", "#7a4fb0"
NAME = {2: "レ", 3: "ミ♭", 7: "ソ", 9: "ラ", 10: "シ♭", 14: "レ"}
# 1つのかっこが、一息。(高さ, 拍の長さ, 自由な長さ(秒))
PHR = [[(9, 4, 4.6)], [(9, 1, 0.5), (10, 1, 0.9), (9, 2, 3.8)], [(7, 1, 0.7), (9, 1, 0.4), (14, 2, 5.2)], [(14, 1, 1.1), (10, 1, 0.6), (9, 2, 2.4)], [(3, 1, 1.6), (2, 3, 5.4)]]
REST_B, REST_F = [0, 0, 0, 0], [1.3, 2.1, 0.8, 2.6]  # 一息と一息の間(秒)


def fig_save(fig, ax, xl, yl, name, dpi=130):
    ax.set_xlim(*xl), ax.set_ylim(*yl), ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def box(ax, x, y, w, h, c, t="", fs=12, tc="white", alpha=1.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=c, alpha=alpha))
    if t:
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=tc)


def line(free):
    """(始まり, 長さ, 高さ, 何番目の息) の並びと、息の区間"""
    at, notes, spans = 0.0, [], []
    for k, ph in enumerate(PHR):
        a = at
        for s, b, f in ph:
            d = f if free else float(b)
            notes.append((at, d, s, k))
            at += d
        spans.append((a, at))
        if k < 4:
            at += (REST_F if free else REST_B)[k]
    return notes, spans


# ---- ex00 ----
fig, ax = start("拍のない時間", "今回　拍を数えずに、息の長さと、間で、時間を作る")
L, W = 3.6, 11.9
ax.text(L - 0.25, 3.35, "これまで\n一定の拍の上に、音を置く", ha="right", va="center", fontsize=11.5, linespacing=1.4)
for i in range(13):
    ax.plot([L + i * W / 12] * 2, [2.75, 3.95], color="#bbb", lw=1.2)
for i, w in ((0, 2), (2, 1), (3, 1), (4, 2), (6, 2), (8, 1), (9, 1), (10, 2)):
    box(ax, L + i * W / 12 + 0.04, 3.05, w * W / 12 - 0.08, 0.6, DARK)
ax.text(L - 0.25, 1.45, "今回\n数える拍がない", ha="right", va="center", fontsize=11.5, linespacing=1.4)
x = L
for w, g in ((2.5, 0.7), (1.6, 1.3), (3.1, 0.4), (1.5, 0)):
    box(ax, x, 1.15, w, 0.6, GREEN, "一息", 12)
    x += w
    if g:
        ax.text(x + g / 2, 1.45, "間", ha="center", va="center", fontsize=14, color=RED, fontweight="bold")
    x += g
ax.text(L, 0.55, "緑 = 一息で吹く音。長さは、毎回違う　　赤 = 音のない「間」。長さは、楽譜に書かれない", fontsize=12)
finish(fig, ax, out)

# ---- ex01、ex02 ----
fig, axs = plt.subplots(2, 1, figsize=(16, 9.2))
for ax, free, t, n in ((axs[0], False, "拍のある形　1拍 = 1秒。音の長さは、1拍の1倍、2倍、3倍、4倍のどれか", "次の音が来る時刻を、拍を数えれば予想できる"), (axs[1], True, "拍のない形　同じ音の並び。音の長さも、間の長さも、そろっていない", "次の音が来る時刻を、数えて予想することはできない。区切りは、息")):
    notes, spans = line(free)
    ax.text(0, 5.35, t, fontsize=15, fontweight="bold")
    for s in range(0, 35):
        if not free and s <= 20:
            ax.plot([s, s], [0.95, 4.6], color="#cccccc", lw=1.2, zorder=0)
        ax.text(s, 0.45, str(s), ha="center", fontsize=10.5, color="#777")
    for a, d, s, k in notes:
        box(ax, a + 0.03, 1.3 + (s - 2) * 0.24, d - 0.06, 0.46, GREEN if k % 2 == 0 else DARK, NAME[s], 11)
    if free:
        for k, (a, b) in enumerate(spans):
            ax.annotate("", xy=(b, 4.85), xytext=(a, 4.85), arrowprops=dict(arrowstyle="<->", color="#555", lw=1.4))
            ax.text((a + b) / 2, 5.0, f"一息 {b - a:.1f}秒", ha="center", fontsize=11, color="#333")
            if k < 4:
                box(ax, b, 1.0, spans[k + 1][0] - b, 3.6, RED, "", alpha=0.12)
                ax.text((b + spans[k + 1][0]) / 2, 2.6, f"間\n{spans[k + 1][0] - b:.1f}秒", ha="center", va="center", fontsize=11, color=RED)
    ax.text(0, -0.15, n, fontsize=13), ax.text(-0.4, 0.5, "秒", ha="right", fontsize=11, color="#777")
    ax.set_xlim(-1, 34.6), ax.set_ylim(-0.4, 5.8), ax.axis("off")
fig.savefig(f"{out}/ex01-拍のある形とない形.png", dpi=120, bbox_inches="tight")
plt.close(fig)

END = dict(bend=((0, -60), (0.15, 0), (0.75, 0), (1, -70)), loud=((0, 0.35), (0.3, 1), (0.7, 0.7), (1, 0.05)), yuri=22)
MID = dict(bend=((0, -30), (0.2, 0), (1, 0)), loud=((0, 0.6), (0.3, 0.9), (1, 0.6)))


def tone(s, d, last):
    return blow(s, d, **(END if last and d > 1.5 else MID))


ev, off = [], 0.0
for free in (False, True):
    notes, spans = line(free)
    for a, d, s, k in notes:
        ev.append((off + a, tone(s, d - 0.02, abs(a + d - spans[k][1]) < 1e-6)))
        if not free and d - 0.02 > 0:
            pass
    if not free:
        for b in range(0, 21):
            ev.append((off + b, 0.5 * CLAVE))
        off += spans[-1][1] + 2.5
        print("ex02 拍のない形の始まり", round(off, 1))
print("ex02", save(f"{out}/ex02-拍のある形とない形の音.wav", ev))

# ---- ex03、ex04 ----
FLAT = dict(bend=((0, 0), (1, 0)), loud=((0, 0.75), (1, 0.75)))
VARY = dict(bend=((0, -110), (0.28, 0), (0.62, 0), (1, -130)), loud=((0, 0.2), (0.4, 1), (0.65, 0.75), (1, 0.04)), yuri=28)
fig, axs = plt.subplots(1, 2, figsize=(15, 5.6))
p = np.linspace(0, 1, 800)
for ax, q, t in ((axs[0], FLAT, "変化のない音"), (axs[1], VARY, "変化のある音　低めから入り、強くなり、低めに戻って消える")):
    c = np.interp(p, *zip(*q["bend"])) + q.get("yuri", 0) * np.sin(2 * np.pi * 4.6 * 6 * p) * np.clip((p - 0.4) / 0.3, 0, 1)
    a = np.interp(p, *zip(*q["loud"]))
    ax.fill_between(p * 6, c - a * 42, c + a * 42, color=GREEN, alpha=0.8, lw=0)
    ax.plot([0, 6], [0, 0], color="#999", lw=1, ls="--")
    ax.text(0, 95, t, fontsize=13.5, fontweight="bold"), ax.text(6.05, 0, "ラ", va="center", fontsize=13)
    ax.set_ylim(-210, 120), ax.set_xlim(-0.2, 6.5), ax.set_yticks([]), ax.set_xlabel("秒", fontsize=12)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
fig.text(0.13, -0.02, "縦の位置 = 音の高さ　　帯の太さ = 音の強さ　　右の音の後半では、高さが細かく揺れる(ユリ)", fontsize=13)
fig.savefig(f"{out}/ex03-1つの音の中の変化.png", dpi=120, bbox_inches="tight")
plt.close(fig)
print("ex04", save(f"{out}/ex04-1つの音の中の変化の音.wav", [(0, blow(9, 6, **FLAT)), (8, blow(9, 6, **VARY))]))

# ---- ex05 ----
fig, ax = plt.subplots(figsize=(14.5, 7.6))
ax.text(0, 9.4, "山口五郎が、同じ題名で残した4つの録音の長さ", fontsize=15.5, fontweight="bold")
for k, (t, m) in enumerate((("日本コロムビア(1975年の表示)", "5:34"), ("ボイジャーに選ばれた録音(1969年)", "12:59"), ("ビクター(1991年)", "20:54"), ("Auvidis(1988年)", "21:34"))):
    v = int(m.split(":")[0]) + int(m.split(":")[1]) / 60
    y = 8.2 - k * 1.05
    box(ax, 0, y, v / 21.6 * 12, 0.7, RED if k == 1 else DARK)
    ax.text(-0.2, y + 0.35, t, ha="right", va="center", fontsize=13), ax.text(v / 21.6 * 12 + 0.15, y + 0.35, m.replace(":", "分") + "秒", va="center", fontsize=13)
ax.text(0, 3.45, "1969年の録音で吹いている段(全部で12段。白は、省いた段)", fontsize=15.5, fontweight="bold")
have = {1, 2, 3, 4, 6, 8, 10, 11, 12}
for d in range(1, 13):
    c = {True: GREEN, False: "white"}[d in have]
    ax.add_patch(Rectangle((d - 1 + 0.04, 2.1), 0.92, 0.9, facecolor=c, edgecolor="#999"))
    ax.text(d - 0.5, 2.55, str(d), ha="center", va="center", fontsize=15, color="white" if d in have else "#888", fontweight="bold")
for a, b, t in ((0, 4, "序　飛来、求愛、巣作り"), (4, 10, "破　ひなの誕生と子育て"), (10, 12, "急　巣立ち、親の死")):
    ax.plot([a + 0.08, b - 0.08], [1.8, 1.8], color="#555", lw=2), ax.text((a + b) / 2, 1.35, t, ha="center", va="center", fontsize=12.5)
ax.text(0, 0.6, "長さの違いは、速さだけでなく、くり返しと段を、どこまで吹くかで生まれる", fontsize=13.5)
fig_save(fig, ax, (-5.4, 14), (0.3, 9.9), "ex05-同じ題名の4つの録音")

# ---- ex06、ex07 ----
CELL = [0.62 * 0.87 ** i for i in range(16)]  # 型の1つ1つの長さ
at, ev, seg = 0.0, [], []
ev.append((at, blow(9, 4.4, **END))), seg.append((0, 4.4, "長い音\n長さは、奏者が決める", GREEN))
at = 5.9
seg.append((4.4, at, "間", RED))
a0 = at
for i, d in enumerate(CELL):
    ev.append((at, blow(10 if i % 2 == 0 else 7, max(d, 0.09), bend=((0, 0), (1, 0)), loud=((0, 0.9), (1, 0.6)))))
    at += d
seg.append((a0, at, "決まった型のくり返し\nだんだん速くなる", DARK))
seg.append((at, at + 1.9, "間", RED))
at += 1.9
ev.append((at, blow(2, 4.8, **END))), seg.append((at, at + 4.8, "長い音", GREEN))
fig, ax = plt.subplots(figsize=(15, 4.4))
for a, b, t, c in seg:
    box(ax, a + 0.02, 1.6, b - a - 0.04, 1.5, c, t, 13, alpha=0.25 if c == RED else 1, tc=RED if c == RED else "white")
q = a0
for d in CELL:
    ax.plot([q, q], [1.05, 1.5], color=DARK, lw=2)
    q += d
ax.text(0, 3.5, "1つの曲の中に、拍を数えられない所と、型をくり返す所がある", fontsize=15, fontweight="bold")
ax.text(0, 0.5, "青い縦線は、型の1つ1つの音の始まり。間隔が、少しずつ短くなる", fontsize=13)
fig_save(fig, ax, (-0.3, at + 5.1), (0.2, 4.0), "ex06-自由な所と型のくり返し")
print("ex07", save(f"{out}/ex07-自由な所と型のくり返しの音.wav", ev), [round(s[0], 1) for s in seg])

# ---- ex08、ex09 ----
GAPS = (0.3, 1.2, 2.4, 5.0)
fig, ax = plt.subplots(figsize=(15, 6.6))
ev, at, mk = [], 0.0, []
for k, g in enumerate(GAPS):
    y = 4.5 - k * 1.3
    box(ax, 0, y, 2.8, 0.8, GREEN, "シ♭ → ラ", 13), box(ax, 2.8 + g, y, 3.4, 0.8, GREEN, "ミ♭ → レ", 13)
    ax.annotate("", xy=(2.8 + g, y + 0.4), xytext=(2.8, y + 0.4), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax.text(2.8 + g / 2, y + 0.62 if g > 1 else y + 0.98, f"{g:g}秒", ha="center", va="center", fontsize=13, color=RED, fontweight="bold")
    mk.append(round(at, 1))
    for d0, s, d, last in ((0, 10, 0.7, 0), (0.7, 9, 2.1, 1), (2.8 + g, 3, 0.9, 0), (3.7 + g, 2, 2.5, 1)):
        ev.append((at + d0, tone(s, d, last)))
    at += 2.8 + g + 3.4 + 2.2
ax.text(0, 5.8, "前と後の音は同じ。間の長さだけを変える", fontsize=15, fontweight="bold")
ax.text(0, 0.05, "1969年の録音を分析した論文では、いちばん長い間は、約2.4秒", fontsize=13)
fig_save(fig, ax, (-0.3, 11.6), (-0.2, 6.2), "ex08-間の長さ")
print("ex09", save(f"{out}/ex09-間の長さの音.wav", ev), mk)

# ---- ex10、ex11 ----
CASE = [("落ち着く音で止まる", [(3, 0.9), (2, 3.2)], [(2, 1.0), (7, 0.5), (9, 2.6)]), ("途中の音で止まる", [(2, 0.9), (3, 3.2)], [(2, 1.0), (7, 0.5), (9, 2.6)])]
fig, ax = plt.subplots(figsize=(15, 4.8))
ev, at, mk = [], 0.0, []
for k, (t, pre, post) in enumerate(CASE):
    y = 2.9 - k * 1.6
    ax.text(-0.2, y + 0.4, t, ha="right", va="center", fontsize=13.5)
    mk.append(round(at, 1))
    x = 0.0
    for part in (pre, None, post):
        if part is None:
            box(ax, x, y, 2.4, 0.8, RED, "間　2.4秒", 13, RED, alpha=0.16)
            x += 2.4
            continue
        for i, (s, d) in enumerate(part):
            box(ax, x + 0.02, y, d - 0.04, 0.8, GREEN, NAME[s], 13)
            ev.append((at + x, tone(s, d, i == len(part) - 1)))
            x += d
    at += x + 2.5
ax.text(0, 4.2, "間の長さも、間の後のフレーズも同じ。間の手前の2つの音だけを、入れ替える", fontsize=15, fontweight="bold")
ax.text(0, 0.55, "上は、レで終わった感じがする。下は、ミ♭のままでは終わらず、次の音を待つ感じがする(推論)", fontsize=13)
fig_save(fig, ax, (-3.3, 10.8), (0.2, 4.6), "ex10-間の手前の音")
print("ex11", save(f"{out}/ex11-間の手前の音の音.wav", ev), mk)

# ---- ex12、ex13 ----
N = 24
same = [0.5] * N
step = [0.8] * 8 + [0.25] * 16
grad = [max(1.35 * 0.86 ** i, 0.07) for i in range(N)]
fig, ax = plt.subplots(figsize=(15, 6.0))
ev, at, mk = [], 0.0, []
for k, (t, v) in enumerate((("同じ間隔で打つ", same), ("途中で、急に速くする", step), ("少しずつ速くする", grad))):
    y, x = 4.0 - k * 1.45, 0.0
    mk.append(round(at, 1))
    for d in v:
        ax.plot([x, x], [y, y + 0.8], color=(GRAY, ORANGE, DARK)[k], lw=3)
        ev.append((at + x, CLAVE))
        x += d
    ax.text(-0.2, y + 0.4, t, ha="right", va="center", fontsize=13.5)
    at += x + 1.6
ax.text(0, 5.3, "24回打つ。縦線が、打つ時刻", fontsize=15, fontweight="bold")
ax.text(0, 0.45, "いちばん下の形では、次に打つまでの間隔が、前の間隔の0.86倍になる(最後の数回は、0.07秒で止める)", fontsize=13)
fig_save(fig, ax, (-3.2, 12.6), (0.1, 5.7), "ex12-序破急の速さ")
print("ex13", save(f"{out}/ex13-序破急の速さの音.wav", ev, echo=0.12), mk)

# ---- ex14 ----
fig, ax = plt.subplots(figsize=(15, 7.2))
ax.text(0, 7.0, "序破急は、大きい単位にも、小さい単位にもある", fontsize=15.5, fontweight="bold")
for k, (t, a, b, c) in enumerate((("一日の能の番組", "最初の演目\n祝いの、素直な曲", "中ほどの演目\nいろいろに工夫した曲", "最後の演目\n激しく動く曲"), ("「巣鶴鈴慕」の12段", "1〜4段\n飛来、求愛、巣作り", "5〜10段\n誕生と子育て", "11〜12段\n巣立ち、親の死"), ("謡の一句(12文字)", "", "", ""), ("前に進む動き", "ゆっくり動き始める", "だんだん速く", "最後は速く、止まる"))):
    y = 5.2 - k * 1.55
    ax.text(-0.2, y + 0.5, t, ha="right", va="center", fontsize=13.5)
    if k == 2:
        box(ax, 0, y, 8.64, 1.0, DARK, "序・破　上の7文字　ゆっくり始めて、だんだん速く", 12.5), box(ax, 8.72, y, 3.28, 1.0, RED, "急　下の5文字\n調子よく止める", 12)
    else:
        for x, w, h, s, col in ((0, 4.3, "序", a, GREEN), (4.38, 4.3, "破", b, DARK), (8.76, 3.24, "急", c, RED)):
            box(ax, x, y, w, 1.0, col, f"{h}　{s}", 12)
fig_save(fig, ax, (-3.4, 12.2), (0.2, 7.5), "ex14-序破急の入れ子")

# ---- ex15 ----
fig, ax = plt.subplots(figsize=(15, 6.8))
ax.text(0, 6.5, "拍のない音楽は、世界のいろいろな所にある", fontsize=15.5, fontweight="bold")
ROW = [("日本", "尺八の本曲、追分節などの民謡"), ("インド", "アーラープ(演奏の初めの、拍のない部分)"), ("ヨーロッパ", "グレゴリオ聖歌。17世紀フランスの、拍子のない前奏曲"), ("モンゴル", "オルティンドー(長い歌)"), ("ルーマニア", "ホラ・ルンガ(長い歌)"), ("インドネシア", "ジャワのパテタン"), ("20世紀から後", "フリージャズ、即興音楽")]
for k, (a, b) in enumerate(ROW):
    y = 5.5 - k * 0.78
    box(ax, 0, y, 3.0, 0.62, DARK, a, 13), box(ax, 3.1, y, 9.4, 0.62, "#eef3fb")
    ax.text(3.35, y + 0.31, b, va="center", fontsize=13)
fig_save(fig, ax, (-0.2, 12.7), (0.6, 6.9), "ex15-世界の拍のない音楽")
