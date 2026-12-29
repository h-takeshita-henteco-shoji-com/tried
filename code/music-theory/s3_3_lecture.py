"""段階3-3(#212)の座学: スウィング(1拍を不揃いに分ける)。

ex00-全体図: 段階3の中の位置と、今回の中身(拍の頭は同じ。裏の位置だけが遅れる)
ex01-比の段階 / ex02-比の段階の音: 1拍を 1:1、1.3:1、3:2、2:1、3:1 に分ける。音は 1:1 → 1.3:1 → 2:1 → 3:1 を4小節ずつ(四分音符 = 120)
ex03-速さと比 / ex04-速さと比の音: 短い音を100ミリ秒に固定すると、速いほど均等に近づく(四分音符 = 160、200、240、300。計算)
ex05-ドラムと独奏 / ex06-ドラムと独奏の音: 独奏の拍の頭だけを30ミリ秒遅らせ、裏をドラムにそろえる(四分音符 = 160)
ex07-リズム隊の役割 / ex08-リズム隊の音: ベース → +ギター → +ハイハット。12小節のブルースの和音(四分音符 = 166)
ex09-曲の形: ワン・オクロック・ジャンプの10回のくり返し。時刻は JAAH の測定値
ex10-スウィングの年表
ex11-機械のスウィング / ex12-機械のスウィングの音: 16分音符2つの分け方を % で表す。50、54、58、66% を2小節ずつ(四分音符 = 90)
音は合成で、曲の引用ではない。12平均律。
使い方: python s3_3_lecture.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from stage3_overview import DARK, GRAY, RED, finish, plt, start

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, ORANGE, GREEN = "#9ecbff", "#e08a00", "#2f8f4e"


def save(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def pair(ax, x, y, w, share, h=0.6, c1=DARK, c2=ORANGE, texts=None, fs=10):
    """横幅 w の1拍を、長い音(share)と短い音に分けて描く"""
    g = 0.03
    ax.add_patch(Rectangle((x + g, y), w * share - 2 * g, h, facecolor=c1))
    ax.add_patch(Rectangle((x + w * share + g, y), w * (1 - share) - 2 * g, h, facecolor=c2))
    if texts:
        ax.text(x + w * share / 2, y + h / 2, texts[0], ha="center", va="center", color="white", fontsize=fs)
        ax.text(x + w * (1 + share) / 2, y + h / 2, texts[1], ha="center", va="center", color="white", fontsize=fs)


# ---- ex00 ----
fig, ax = start("スウィング", "今回　1拍を、不揃いな長さに分ける")
L, W = 3.0, 3.1
for y, share, lab, c2 in ((2.75, 1 / 2, "均等な8分音符", RED), (1.55, 2 / 3, "スウィング\n(例: 2対1)", ORANGE)):
    ax.text(L - 0.15, y + 0.35, lab, ha="right", va="center", fontsize=12)
    for b in range(4):
        pair(ax, L + b * W, y, W, share, h=0.7, c2=c2, texts=("拍の頭", "裏"), fs=11)
for b in range(4):
    ax.text(L + b * W + 0.1, 3.65, str(b + 1), fontsize=13, color="#444")
    ax.plot([L + b * W] * 2, [1.4, 3.55], color="#000", lw=1.5)
ax.plot([L + 4 * W] * 2, [1.4, 3.55], color="#000", lw=1.5)
ax.text(L + 2 * W, 0.75, "拍の頭の位置は変わらない。裏の位置だけが遅れて、長い音と短い音が交互に並ぶ", ha="center", fontsize=13)
finish(fig, ax, out)

# ---- ex01 ----
ROWS = [(1 / 2, "1 : 1", "均等。ストレートとも呼ぶ", RED), (1.3 / 2.3, "1.3 : 1", "ジャズの独奏の多くは、このくらい", ORANGE),
        (3 / 5, "3 : 2", "1拍を5等分して、3つ分と2つ分", ORANGE), (2 / 3, "2 : 1", "1拍を3等分して、2つ分と1つ分(3連符の揺れ)", ORANGE),
        (3 / 4, "3 : 1", "1拍を4等分して、3つ分と1つ分(付点8分音符と16分音符)", ORANGE)]
fig, ax = plt.subplots(figsize=(13, 6.4))
ax.text(0, 6.5, "1拍(四分音符 = 120 のとき、500ミリ秒)を、2つの音に分ける。数字は、それぞれの音の長さ(ミリ秒)", fontsize=11)
for i, (s, ratio, note, c) in enumerate(ROWS):
    y = 5.3 - i * 1.15
    ax.text(-0.2, y + 0.3, ratio, ha="right", va="center", fontsize=15, fontweight="bold")
    pair(ax, 0, y, 7, s, c2=c, texts=(f"{s * 500:.0f}", f"{(1 - s) * 500:.0f}"), fs=12)
    ax.text(7.25, y + 0.3, note, va="center", fontsize=11)
for x in (0, 7):
    ax.plot([x, x], [0.55, 6.1], color="#000", lw=1.5)
ax.plot([3.5, 3.5], [0.55, 6.1], color=RED, lw=1.2, ls="--")
ax.text(3.5, 0.2, "1拍の真ん中", ha="center", fontsize=10, color=RED)
ax.text(0, 0.2, "拍の頭", ha="center", fontsize=10)
ax.text(7, 0.2, "次の拍の頭", ha="center", fontsize=10)
save(fig, ax, (-1.4, 13.4), (0, 6.9), "ex01-比の段階")

# ---- ex03 ----
fig, ax = plt.subplots(figsize=(13, 5.6))
ax.text(0, 5.5, "短い音の長さを100ミリ秒に固定して、曲を速くする(計算)。横の長さは、実際の時間に合わせた", fontsize=11)
for i, bpm in enumerate((160, 200, 240, 300)):
    ms, y = 60000 / bpm, 4.3 - i * 1.1
    long = ms - 100
    ax.text(-0.15, y + 0.3, f"四分音符 = {bpm}", ha="right", va="center", fontsize=12)
    pair(ax, 0, y, ms / 50, long / ms, texts=(f"{long:.0f}", "100"), fs=12)
    ax.text(ms / 50 + 0.25, y + 0.3, f"{long / 100:g} : 1" + {200: "　ちょうど、3連符の揺れ", 300: "　均等になる"}.get(bpm, ""), va="center", fontsize=13, fontweight="bold")
ax.text(0, 0.35, "速くなるほど、長い音だけが短くなる。そのため、比は 1 : 1 に近づく", fontsize=12)
save(fig, ax, (-2.1, 11.5), (0.1, 5.9), "ex03-速さと比")

# ---- ex05 ----
BEAT, LATE = 375, 30
S = 11 / (2 * BEAT)  # 2拍で横幅11
fig, ax = plt.subplots(figsize=(13, 6.8))
RED2 = [("手順1 ドラムが、2対1で刻む", "ドラム", 0, 0, DARK, ORANGE), ("手順2 独奏が、ドラムと同じ位置で鳴る", "独奏", 0, 0, GREEN, GREEN),
        ("手順3 独奏の、拍の頭だけを30ミリ秒遅らせる。裏は、ドラムにそろえる", "独奏", LATE, 0, GREEN, GREEN)]
for i, (title, lab, dh, du, c1, c2) in enumerate(RED2):
    y = 5.2 - i * 1.75
    ax.text(0, y + 0.85, title, fontsize=11.5, bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=5)
    ax.text(-0.2, y + 0.3, lab, ha="right", va="center", fontsize=12)
    for b in range(2):
        a, u, e = b * BEAT + dh, b * BEAT + 250 + du, (b + 1) * BEAT + dh
        for x0, x1, c, al in ((a, u, c1, 1), (u, e, c2, 0.55 if c2 == GREEN else 1)):
            ax.add_patch(Rectangle((x0 * S + 0.03, y), (x1 - x0) * S - 0.06, 0.6, facecolor=c, alpha=al))
            ax.text((x0 + x1) / 2 * S, y + 0.3, f"{x1 - x0:.0f}", ha="center", va="center", color="white", fontsize=12)
    ax.text(11.75, y + 0.3, f"{(250 + du - dh) / (BEAT - 250 - du + dh):.2g} : 1", va="center", fontsize=14, fontweight="bold")
for b in range(3):
    ax.plot([b * BEAT * S] * 2, [1.5, 6.4 if b else 5.9], color="#000", lw=1.3, ls="--", zorder=0)
for b in range(2):
    ax.plot([(b * BEAT + 250) * S] * 2, [1.5, 5.9], color=ORANGE, lw=1.3, ls="--", zorder=0)
    ax.annotate("", xy=((b * BEAT + LATE) * S, 1.35), xytext=(b * BEAT * S, 1.35), arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    ax.text((b * BEAT + 15) * S, 0.95, "30だけ遅い", ha="center", fontsize=10, color=RED)
    ax.text((b * BEAT + 250) * S, 1.15, "裏はそろう", ha="center", fontsize=10, color=ORANGE)
ax.text(0, 0.35, "黒い点線 = ドラムの拍の頭　橙の点線 = ドラムの裏　数字は音の長さ(ミリ秒)。四分音符 = 160(1拍 = 375ミリ秒)での計算", fontsize=10.5)
save(fig, ax, (-1.1, 13.2), (0.1, 6.7), "ex05-ドラムと独奏")

# ---- ex07 ----
fig, ax = plt.subplots(figsize=(13, 6.2))
for b in range(4):
    ax.text(b * 3 + 0.1, 6.0, str(b + 1), fontsize=14, color="#444")


def grid(y, label, hits, note):
    """1小節を12に分け(1拍 = 3つ)、hits の (位置, 長さ, 色, 文字) を塗る"""
    for p in range(12):
        ax.add_patch(Rectangle((p, y), 1, 0.7, facecolor="white", edgecolor=GRAY))
    for p, n, c, t in hits:
        ax.add_patch(Rectangle((p + 0.04, y + 0.04), n - 0.08, 0.62, facecolor=c))
        ax.text(p + n / 2, y + 0.35, t, ha="center", va="center", color="white", fontsize=10)
    ax.text(-0.2, y + 0.35, label, ha="right", va="center", fontsize=12)
    ax.text(0, y + 0.92, note, fontsize=11, bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=5)


grid(4.6, "ベース", [(b * 3, 3, DARK, "") for b in range(4)], "手順1 ベースが、4つの拍すべてで、違う高さの音を弾く(ウォーキング・ベース)")
grid(2.9, "ギター", [(b * 3, 1.2, GREEN, "ジャッ") for b in range(4)], "手順2 ギターが、4つの拍すべてで、和音を短く刻む")
grid(1.2, "ハイハット", [(0, 3, ORANGE, "開く"), (3, 2, RED, "閉じる"), (5, 1, ORANGE, "短く"), (6, 3, ORANGE, "開く"), (9, 2, RED, "閉じる"), (11, 1, ORANGE, "短く")],
     "手順3 ハイハットが、不揃いな刻みを足す。2拍目と4拍目で、足で閉じる")
for b in range(5):
    ax.plot([b * 3] * 2, [1.1, 5.4], color="#000", lw=2 if b in (0, 4) else 1)
ax.text(0, 0.55, "4つの拍を、ベースとギターが示す。バスドラムは、拍を示す役から外れて、アクセントに使える", fontsize=11.5)
save(fig, ax, (-1.8, 12.4), (0.3, 6.5), "ex07-リズム隊の役割")

# ---- ex09 ----
STARTS = [11.27, 28.44, 45.54, 62.52, 79.32, 96.41, 113.2, 130.39, 147.31, 164.11]  # 各回の始まりの秒。JAAH(Jazz Audio-Aligned Harmony)が録音から測った拍の時刻
CH = [("ピアノ", "カウント・ベイシー", "ヘ長調", BLUE), ("ピアノ", "主題に近い旋律", "ヘ長調", BLUE), ("テナー・サックス", "ハーシャル・エヴァンス", "変ニ長調", "#bfe3c8"),
      ("トロンボーン", "ジョージ・ハント", "変ニ長調", "#bfe3c8"), ("テナー・サックス", "レスター・ヤング", "変ニ長調", "#bfe3c8"), ("トランペット", "バック・クレイトン", "変ニ長調", "#bfe3c8"),
      ("ベースとピアノ", "ウォルター・ペイジ", "変ニ長調", "#ffe0b0"), ("全員のリフ", "サックスは1小節の形", "変ニ長調", "#f6c0c0"), ("全員のリフ", "サックスは4小節の形", "変ニ長調", "#f6c0c0"), ("全員のリフ", "サックスは1小節の形", "変ニ長調", "#f6c0c0")]
fig, ax = plt.subplots(figsize=(14, 5.4))
ax.add_patch(Rectangle((0, 3.2), 1.7, 1.3, facecolor="#eee", edgecolor="#666"))
ax.text(0.85, 3.85, "前奏\n8小節", ha="center", va="center", fontsize=10)
ax.text(0, 4.6, "0:00", fontsize=10, color="#666")
for i, (a, b, key, c) in enumerate(CH):
    x, y = (1.8 + i * 2.55, 3.2) if i < 5 else (1.8 + (i - 5) * 2.55, 0.9)
    ax.add_patch(Rectangle((x, y), 2.45, 1.3, facecolor=c, edgecolor="#666"))
    ax.text(x + 1.22, y + 0.65, f"{i + 1}回目　{a}\n{b}\n{key}", ha="center", va="center", fontsize=9.5, linespacing=1.6)
    s = int(STARTS[i])
    ax.text(x, y + 1.4, f"{s // 60}:{s % 60:02d}", fontsize=10, color="#666")
ax.text(0, 0.35, "1つの箱が、12小節のブルース1回分。時刻は、録音の拍を測ったデータ(JAAH)から", fontsize=11)
save(fig, ax, (-0.1, 14.7), (0.1, 5.0), "ex09-曲の形")

# ---- ex10 ----
EV = [("1690〜1780年ごろ", "フランスで、同じ長さに書いた音符を、不揃いに弾く習慣(ノート・イネガル)が広まる", DARK),
      ("1920年代", "ジャズが、2拍を強調する形から、4つの拍を均等に刻む形へ移る。低音は、チューバから弦のベースへ", DARK),
      ("1926年ごろ", "手でも足でも鳴らせる、高いハイハットの台ができる", DARK),
      ("1935年", "ベニー・グッドマンの公演をきっかけに、スウィングが全米で流行する", DARK),
      ("1937年", "「ワン・オクロック・ジャンプ」を録音。ジョー・ジョーンズが、ハイハットで拍を刻む", RED),
      ("1940年代", "ビバップ。刻みは、ハイハットからライド・シンバルへ移る", DARK),
      ("1979年", "ロジャー・リンのドラムマシン LM-1。スウィングの比を、数字で選べるようになる", DARK),
      ("2002〜2022年", "録音を測り、比が速さで変わることや、独奏者の拍の頭が遅れることを確かめる研究が出る", DARK)]
fig, ax = plt.subplots(figsize=(13, 5.8))
ax.plot([0, 0], [0.4, len(EV) * 0.7 + 0.1], color="#333", lw=2)
for i, (yr, tx, c) in enumerate(EV):
    y = (len(EV) - i) * 0.7 - 0.05
    ax.plot(0, y, "o", color=c, ms=9)
    ax.text(-0.25, y, yr, ha="right", va="center", fontsize=11.5, color=c)
    ax.text(0.25, y, tx, va="center", fontsize=11.5, color=c)
save(fig, ax, (-2.6, 11.6), (0.2, 6.0), "ex10-スウィングの年表")

# ---- ex11 ----
fig, ax = plt.subplots(figsize=(13, 5.8))
ax.text(0, 6.0, "8分音符1つ分の時間を、2つの16分音符に分ける。% は、1つ目の音が占める割合", fontsize=11)
for i, k in enumerate(range(6)):
    n, y = 12 + k, 5.0 - i * 0.85
    pc = [50, 54, 58, 62, 66, 70][k]
    ax.text(-0.2, y + 0.3, f"{pc}%", ha="right", va="center", fontsize=14, fontweight="bold")
    for p in range(24):
        ax.add_patch(Rectangle((p * 0.3, y), 0.3, 0.55, facecolor=DARK if p < n else ORANGE, edgecolor="white", lw=0.8))
    ax.text(7.5, y + 0.28, f"{n} : {24 - n}　" + {0: "均等", 1: "刻み1つ分だけ、2つ目を遅らせる", 2: "刻み2つ分", 3: "刻み3つ分", 4: "2 : 1 と同じ。3連符の揺れ", 5: "刻み5つ分"}[k], va="center", fontsize=11.5)
ax.text(0, 0.25, "1つのます目が、機械の刻み1つ(8分音符の24分の1)。2つ目の音を、刻みの数だけ遅らせて、不揃いを作る", fontsize=11)
save(fig, ax, (-1.0, 12.6), (0.1, 6.3), "ex11-機械のスウィング")

# ---- 音 ----
LINE = [0, 4, 7, 9, 12, 9, 7, 4]  # ド ミ ソ ラ ド ラ ソ ミ(この回のために作った、和音の音を上り下りする形)
t, at = Track(120), 0
for s in (1 / 2, 1.3 / 2.3, 2 / 3, 3 / 4):
    for bar in range(4):
        for b in range(4):
            t.add(HAT, at + b, 0.32 if b % 2 else 0.24)
            t.add(HAT, at + b + s, 0.2)
            t.add(pluck(hz(LINE[b * 2]), 0.5 * s * 0.8), at + b, 0.45)
            t.add(pluck(hz(LINE[b * 2 + 1]), 0.5 * (1 - s) * 0.8), at + b + s, 0.38)
            t.add(pluck(hz([0, 4, 7, 9][b] - 24), 0.4), at + b, 0.45)
        at += 4
    at += 2
t.save(f"{out}/ex02-比の段階の音.wav")

t, sec = Track(60), 0  # 速さが変わるので、1拍 = 1秒として、秒で置く
for bpm in (160, 200, 240, 300):
    bt = 60 / bpm
    for bar in range(6):
        for b in range(4):
            t.add(HAT, sec + b * bt, 0.34 if b % 2 else 0.24)
            if b % 2:
                t.add(HAT, sec + (b + 1) * bt - 0.1, 0.24)
            t.add(pluck(hz([0, 4, 7, 9][b] - 24 + (5 if bar in (2, 3) else 0)), bt * 0.8), sec + b * bt, 0.5)
        sec += 4 * bt
    sec += 0.8
t.save(f"{out}/ex04-速さと比の音.wav")

SOLO = [0, 4, 7, 9, 12, 9, 7, 4, 5, 9, 12, 14, 12, 9, 7, 4]
t, sec, bt = Track(60), 0, 0.375
for dh, du in ((0, 0), (0.03, 0), (0.03, 0.03)):
    for bar in range(4):
        for b in range(4):
            t.add(HAT, sec + b * bt, 0.34 if b % 2 else 0.26)
            t.add(HAT, sec + b * bt + 0.25, 0.2)
            t.add(pluck(hz([0, 4, 7, 9][b] - 24 + (5 if bar % 2 else 0)), 0.3), sec + b * bt, 0.45)
            i = (bar % 2) * 8 + b * 2
            t.add(pluck(hz(SOLO[i]), 0.2), sec + b * bt + dh, 0.42)
            t.add(pluck(hz(SOLO[i + 1]), 0.11), sec + b * bt + 0.25 + du, 0.38)
        sec += 4 * bt
    sec += 0.8
t.save(f"{out}/ex06-ドラムと独奏の音.wav")

# 12小節のブルース(ヘ長調): (和音の根音, 長三和音か属七か短七か)。根音はドからの半音
F, BB, D, G, C = 5, 10, 2, 7, 0
BLUES = [(F, 0), (BB, 7), (F, 0), (F, 7), (BB, 7), (BB, 7), (F, 0), (D, 7), (G, -7), (C, 7), (F, 0), (C, 7)]
TONES = {0: (4, 7, 9), 7: (4, 7, 10), -7: (3, 7, 10)}
t, at = Track(166), 0
for bar in range(20):
    root, kind = BLUES[(bar - 8) % 12] if bar >= 8 else BLUES[0 if bar % 4 != 1 else 1]
    tones = TONES[kind]
    walk = (0, tones[0], tones[1], tones[2])
    for b in range(4):
        t.add(pluck(hz(root + walk[b] - 29 if root > 6 else root + walk[b] - 24), 0.34), at + b, 0.6)
        if bar >= 4:
            for n in tones:
                t.add(pluck(hz(root + n - 12), 0.05), at + b, 0.13 if b % 2 == 0 else 0.17)
        if bar >= 8:
            t.add(HAT, at + b, 0.36 if b % 2 else 0.26)
            if b % 2:
                t.add(HAT, at + b + 2 / 3, 0.22)
    at += 4
t.add(pluck(hz(F - 24), 0.8), at, 0.6)
t.save(f"{out}/ex08-リズム隊の音.wav")

t, at = Track(90), 0
for k in (12, 13, 14, 16):
    for bar in range(2):
        for e in range(8):
            t.add(HAT, at + e / 2, 0.32)
            t.add(HAT, at + e / 2 + k / 24 / 2, 0.2)
        for p, x, g in ((0, KICK, 0.9), (1, SNARE, 0.6), (1.5 + k / 48, KICK, 0.7), (2.5, KICK, 0.8), (3, SNARE, 0.6)):
            t.add(x, at + p, g)
        at += 4
    at += 1
t.save(f"{out}/ex12-機械のスウィングの音.wav")
