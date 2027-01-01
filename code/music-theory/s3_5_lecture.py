"""段階3-5(#214)の座学: 拍からずらす演奏(楽器ごとに、目盛りからわずかに早く、遅く鳴らす)。

ex00-全体図: 段階3の中の位置と、今回の中身
ex01-ずれの大きさ / ex02-ずれの大きさの音: スネアを 0、10、25、65、111 ミリ秒遅らせる(2小節ずつ)
ex03-早いと遅い / ex04-早いと遅いの音: スネアを、目盛りどおり → 40ミリ秒早く → 40ミリ秒遅く(4小節ずつ)
ex05-クオンタイズ / ex06-クオンタイズの音: ばらついた演奏 → 100% → 50%(4小節ずつ)。ばらつきは乱数で作ったもので、人の演奏ではない
ex07-遅くするとずれが広がる / ex08-遅くするとずれが広がる音: 四分音符 = 120 の演奏を、録音ごと 0.6倍の速さにする(4小節ずつ)
ex09-均等とスウィングを重ねる / ex10-均等とスウィングを重ねる音: 全部均等 → 全部スウィング(2対1) → ハイハットだけ均等(4小節ずつ)
ex11-楽器ごとにずらす手順 / ex12-楽器ごとにずらす手順の音: 全部目盛りどおり → スネアを早く → バスドラムを遅く → ベースをもっと遅く(4小節ずつ)
ex13-年表
特に書かない限り、四分音符 = 90(1拍 667 ミリ秒)。音は合成で、曲の引用ではない。
使い方: python s3_5_lecture.py <出力フォルダ>
"""
import sys
import wave

import numpy as np
from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from stage3_overview import DARK, GRAY, RED, finish, plt, start
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, BASSC = "#e08a00", "#3a3a3a"
B = 90
BEAT = 60000 / B  # 1拍のミリ秒
S16 = BEAT / 4
K, S, BS = [0, 7, 10], [4, 12], {0: (0, 1.4), 7: (3, 0.8), 10: (5, 1.4)}  # 今回のための型。16分音符の位置


def save(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def grid(ax, x0, w, n, y0, y1, beat=4):
    for i in range(n + 1):
        ax.plot([x0 + w / n * i] * 2, [y0, y1], color="#555" if i % beat == 0 else "#bbb", lw=1.4 if i % beat == 0 else 0.8, zorder=1)


def hit(ax, x, y, c, w=0.13, h=0.6, alpha=1):
    """左の端が、鳴り始めの時刻"""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=c, alpha=alpha, zorder=3))


def label(ax, y, t, fs=12, x=-0.2):
    ax.text(x, y + 0.3, t, ha="right", va="center", fontsize=fs, linespacing=1.3)


# ---- ex00 ----
fig, ax = start("拍からずらす", "今回　楽器ごとに、目盛りからわずかに早く、遅く鳴らす")
L, W = 3.6, 11.6
for y, dx, lab in ((2.45, (0, 0), "前の4回\nドラム全体が\n同じ目盛りに乗る"), (0.95, (-0.2, 0.22), "今回\nドラムの中で\n楽器ごとに外れる")):
    ax.text(L - 0.3, y + 0.5, lab, ha="right", va="center", fontsize=11.5, linespacing=1.4)
    grid(ax, L, W, 8, y - 0.1, y + 1.15, 2)
    for i in range(8):
        hit(ax, L + W / 8 * i, y + 0.75, ORANGE, h=0.3)
        if i in (2, 6):
            hit(ax, L + W / 8 * i + dx[0], y + 0.38, RED, h=0.3)
        if i in (0, 3, 5):
            hit(ax, L + W / 8 * i + (dx[1] if i else 0), y, DARK, h=0.3)
ax.text(L, 0.4, "橙 = ハイハット　赤 = スネア　青 = バスドラム　縦の線 = 目盛り(拍を決まった比で分けた時刻)", fontsize=11.5)
finish(fig, ax, out)

# ---- ex01 ---- 横は実際の時間
fig, ax = plt.subplots(figsize=(14, 5.4))
u = 12 / S16
ax.plot([0, 12], [2, 2], color="#444", lw=2)
for ms, t, c, up in ((0, "目盛り\n(ぴったり)", "#444", 1), (8, "約8ミリ秒\n実験で気づける境目\n(8分音符の間隔のとき)", ORANGE, 0), (25, "25ミリ秒\nスネアをずらす実験で\n使った最大のずれ", DARK, 1), (39, "39ミリ秒\n前回のモチーフで\n遅らせた1音", "#2f8f4e", 0),
                     (65, "約65ミリ秒\n評伝が取り上げる\nディラのスネア", RED, 1), (S16 / 3, None, None, 0), (S16, "167ミリ秒\n次の16分音符", "#444", 1)):
    if not t:
        continue
    ax.plot([ms * u] * 2, [2, 2.7 if up else 1.3], color=c, lw=2)
    ax.plot(ms * u, 2, "o", color=c, ms=9)
    ax.text(ms * u, 2.8 if up else 1.2, t, ha="center", va="bottom" if up else "top", fontsize=11.5, color=c, linespacing=1.4)
ax.text(0, -0.25, "四分音符 = 90 のとき。1拍は667ミリ秒、16分音符1つ分は167ミリ秒(計算)", fontsize=11.5)
save(fig, ax, (-1.3, 13), (-0.5, 4.2), "ex01-ずれの大きさ")


def bar_fig(name, rows, note, figsize=(14, 5.6), lab_w=-2.6):
    """rows: (行の名前, [(楽器の名前, 位置のリスト, ずれミリ秒, 色)])。1小節を横 16 で描く"""
    n = sum(len(r[1]) for r in rows)
    fig, ax = plt.subplots(figsize=figsize)
    y = n * 0.8 + len(rows) * 0.55
    top = y
    for title, lanes in rows:
        y -= 0.55
        ax.text(0, y + 0.12, title, fontsize=12.5, fontweight="bold")
        y0 = y
        for lab, pos, ms, c in lanes:
            y -= 0.8
            label(ax, y, lab, 11)
            for i in pos:
                d = ms(i) if callable(ms) else ms
                if d:
                    ax.add_patch(Rectangle((i, y), 0.13, 0.6, fill=False, edgecolor="#999", ls=":", zorder=2))
                hit(ax, i + d / S16, y, c)
        grid(ax, 0, 16, 16, y - 0.05, y0)
    for b in range(4):
        ax.text(b * 4 + 0.05, top + 0.02, f"{b + 1}拍目", fontsize=11, color="#444")
    ax.text(0, -0.45, note, fontsize=11.5)
    save(fig, ax, (lab_w, 16.3), (-0.7, top + 0.4), name)


H8 = range(0, 16, 2)
LATE = 40


def three(s=0, k=0):
    return [("ハイハット", H8, 0, ORANGE), ("スネア", S, s, RED), ("バスドラム", K, k, DARK)]


bar_fig("ex03-早いと遅い", [("目盛りどおり", three()), (f"スネアだけを{LATE}ミリ秒早くする", three(-LATE)), (f"スネアだけを{LATE}ミリ秒遅くする", three(LATE))],
        "点線 = 元の場所。ハイハットとバスドラムは、3つとも同じ", (14, 8.4))

# ---- ex05 ---- 乱数で作った、ばらついた演奏
rng = np.random.default_rng(214)
JIT = {(n, bar, i): float(np.clip(rng.normal(0, 28), -55, 55)) for bar in range(4) for n, ps in (("H", H8), ("S", S), ("K", K)) for i in ps}


def jit(n, q, bar=0):
    return lambda i: JIT[n, bar, i] * (1 - q)


bar_fig("ex05-クオンタイズ", [(t, [("ハイハット", H8, jit("H", q), ORANGE), ("スネア", S, jit("S", q), RED), ("バスドラム", K, jit("K", q), DARK)])
                         for t, q in (("元の演奏(ばらつきがある)", 0), ("クオンタイズ 100%: 目盛りにぴったりそろえる", 1), ("クオンタイズ 50%: 目盛りまでの距離を、半分に縮める", 0.5))],
        "点線 = 目盛りの場所。元の演奏のばらつきは、乱数で作った見本", (14, 8.4))

# ---- ex07 ----
fig, ax = plt.subplots(figsize=(14, 4.9))
D, SLOW = 24, 0.6
for y, sp, t in ((3.0, 1, "元の録音　四分音符 = 120"), (1.0, SLOW, "0.6倍の速さで再生　四分音符 = 72")):
    b = 500 / sp
    s = 12 / (2 * 500 / SLOW)  # 1ミリ秒の幅
    ax.text(0, y + 1.05, t, fontsize=12.5, fontweight="bold")
    for i in range(3):
        ax.plot([b * i * s] * 2, [y - 0.05, y + 0.9], color="#555", lw=1.4)
    hit(ax, 0, y + 0.15, DARK, 0.09)
    hit(ax, (b + D / sp) * s, y + 0.15, RED, 0.09)
    ax.annotate(f"ずれ {D / sp:.0f}ミリ秒", ((b + D / sp) * s + 0.12, y + 0.45), ((b + D / sp) * s + 0.5, y + 0.45), va="center", fontsize=13, color=RED, arrowprops=dict(arrowstyle="-", color=RED))
    ax.text(b / 2 * s, y + 0.45, f"1拍 {b:.0f}ミリ秒", ha="center", va="center", fontsize=12)
ax.text(0, 0.3, "青 = 1拍目の音　赤 = 2拍目の音。横の長さは、実際の時間に合わせた。拍に対するずれの割合は、どちらも約5%で変わらない(計算)", fontsize=11.5)
save(fig, ax, (-0.3, 12.6), (0.1, 4.5), "ex07-遅くするとずれが広がる")

# ---- ex09 ---- 1拍を拡大
fig, ax = plt.subplots(figsize=(14, 5.4))
ST, SW = [0, .25, .5, .75, 1], [0, 1 / 3, .5, 5 / 6, 1]
for y, lab, ps, c in ((3.4, "均等な刻み\n(1対1)", ST, ORANGE), (2.3, "スウィングの刻み\n(2対1)", SW, DARK)):
    label(ax, y, lab)
    for a, b in zip(ps, ps[1:]):
        ax.add_patch(Rectangle((a * 12 + 0.03, y), (b - a) * 12 - 0.06, 0.6, facecolor=c, alpha=0.25))
        hit(ax, a * 12, y, c, 0.1)
        ax.text((a + b) * 6, y + 0.3, f"{(b - a) * BEAT:.0f}ミリ秒", ha="center", va="center", fontsize=11.5)
label(ax, 0.9, "2つを\n同時に鳴らす")
for ps, c, y in ((ST, ORANGE, 1.2), (SW, DARK, 0.9)):
    for a in ps[:-1]:
        hit(ax, a * 12, y, c, 0.1, 0.3)
for a, b in ((.25, 1 / 3), (.75, 5 / 6)):
    ax.annotate("", (b * 12 + 0.05, 0.75), (a * 12, 0.75), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.8))
    ax.text((a + b) * 6, 0.35, f"{BEAT / 12:.0f}ミリ秒ずれる", ha="center", fontsize=12, color=RED)
for a in (0, .5):
    ax.text(a * 12 + 0.05, 1.65, "そろう", fontsize=12, color="#2f8f4e")
ax.text(0, 4.35, "1拍を拡大した図(四分音符 = 90)", fontsize=12.5, fontweight="bold")
save(fig, ax, (-2.5, 12.3), (0.1, 4.8), "ex09-均等とスウィングを重ねる")

# ---- ex11 ----
SE, KL, BL = -40, 30, 65
bar_fig("ex11-楽器ごとにずらす手順", [("手順1 全部の楽器を、目盛りに乗せる", three()[:1] + [("スネア", S, 0, RED), ("バスドラム", K, 0, DARK), ("ベース", BS, 0, BASSC)]),
                             (f"手順2 スネアを{-SE}ミリ秒早くする", [("スネア", S, SE, RED)]),
                             (f"手順3 バスドラムを{KL}ミリ秒遅くする(1拍目は動かさない)", [("バスドラム", K, lambda i: KL if i else 0, DARK)]),
                             (f"手順4 ベースを{BL}ミリ秒遅くする", [("ベース", BS, BL, BASSC)])],
        "点線 = 元の場所。ハイハットは最後まで目盛りどおり。ずらす量は、聴き比べのために決めた値", (14, 8.4))

# ---- ex13 ----
EV = [("1979〜80年", "ロジャー・リンのドラムマシン LM-1。クオンタイズとスウィングの機能を持つ"), ("1980年代後半", "リンが設計した MPC60。楽器ごとに時刻をずらせる"),
      ("1995年", "ザ・ファーサイド「Runnin'」(制作 J・ディラ)"), ("2000年", "ディアンジェロ「Voodoo」。人のドラマーとベース奏者が、ずれた演奏を手で行う"),
      ("2006年", "J・ディラ「Donuts」。発売の3日後に、32歳で亡くなる"), ("2013〜17年", "ずれの大きさとグルーヴの関係を、聴き手に評価してもらう実験が続く"), ("2022年", "評伝「Dilla Time」")]
fig, ax = plt.subplots(figsize=(14, 5.6))
ax.plot([0, 0], [-6.4, 0.4], color="#444", lw=2)
for i, (y, t) in enumerate(EV):
    c = RED if y == "2006年" else DARK
    ax.plot(0, -i, "o", color=c, ms=9)
    ax.text(-0.25, -i, y, ha="right", va="center", fontsize=12, color=c, fontweight="bold")
    ax.text(0.25, -i, t, va="center", fontsize=12, color=c if c == RED else "#222")
save(fig, ax, (-2.4, 11.5), (-6.6, 0.6), "ex13-年表")


# ==== 音 ====
def z(_):
    return 0


def groove(t, bar, s=z, k=z, h=z, b=None, beat=BEAT, h16=False):
    """s、k、h、b は、16分音符の位置を渡すと、ずれのミリ秒を返す関数"""
    def at(i, f):
        return max(0, bar * 4 + i / 4 + f(i) / beat)
    for i in range(16) if h16 else H8:
        t.add(HAT, at(i, h), 0.42 if i % 4 == 0 else 0.3 if i % 2 == 0 else 0.22)
    for i in S:
        t.add(SNARE, at(i, s), 0.75)
    for i in K:
        t.add(KICK, at(i, k), 1.0 if i == 0 else 0.85)
    if b:
        for i, (n, d) in BS.items():
            t.add(pluck(hz(n - 24), d * 0.3), at(i, b), 0.6)


def c(ms):
    return lambda i: ms


def sections(name, fns, bars=4, gap=0.5):
    t = Track(B)
    for j, fn in enumerate(fns):
        st = j * (bars + gap / 4 * 4 / 2)  # 区切りは2拍
        print("  ", name, f"{j + 1}つ目", round((st * 4) * 60 / B, 1), "秒から")
        for bar in range(bars):
            fn(t, st + bar, bar)
    t.save(f"{out}/{name}.wav")


sections("ex02-ずれの大きさの音", [lambda t, p, bar, ms=ms: groove(t, p, s=c(ms)) for ms in (0, 10, 25, 65, 111)], 2)
sections("ex04-早いと遅いの音", [lambda t, p, bar, ms=ms: groove(t, p, s=c(ms)) for ms in (0, -LATE, LATE)])
sections("ex06-クオンタイズの音", [lambda t, p, bar, q=q: groove(t, p, s=jit("S", q, bar), k=jit("K", q, bar), h=jit("H", q, bar)) for q in (0, 1, 0.5)])


def swing(i):
    return BEAT / 12 if i % 2 else 0


sections("ex10-均等とスウィングを重ねる音", [lambda t, p, bar: groove(t, p, b=z, h16=True), lambda t, p, bar: groove(t, p, k=swing, h=swing, b=swing, h16=True),
                                  lambda t, p, bar: groove(t, p, k=swing, b=swing, h16=True)])


def kl(i):
    return KL if i else 0


sections("ex12-楽器ごとにずらす手順の音", [lambda t, p, bar: groove(t, p, b=z), lambda t, p, bar: groove(t, p, s=c(SE), b=z), lambda t, p, bar: groove(t, p, s=c(SE), k=kl, b=z),
                                lambda t, p, bar: groove(t, p, s=c(SE), k=kl, b=c(BL))])

# ex08: 元の演奏を作り、録音ごと遅くする(高さも下がる)
t = Track(120)
for bar in range(4):
    groove(t, bar, s=c(D), b=z, beat=500)
path = f"{out}/ex08-遅くするとずれが広がる音.wav"
t.save(path)
with wave.open(path) as w:
    y = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
y = y[:int(RATE * 8.4)]
slow = np.interp(np.arange(0, len(y) - 1, SLOW), np.arange(len(y)), y)
_save(path, np.concatenate([y, np.zeros(RATE // 2), slow]), 0.5)
import subprocess  # noqa: E402
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-b:a", "128k", path[:-4] + ".mp3"], check=True)
print("   ex08 2つ目", 8.9, "秒から", round((len(y) + RATE // 2 + len(slow)) / RATE, 1), "秒")
