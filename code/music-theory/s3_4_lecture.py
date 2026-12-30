"""段階3-4(#213)の座学: 16ビート(1拍を4つに細かく分ける)。

ex00-全体図: 段階3の中の位置と、今回の中身(音を置ける場所が、1小節に8か所から16か所へ増える)
ex01-刻みの細かさ / ex02-刻みの細かさの音: 1拍を1つ、2つ、4つに分ける(四分音符 = 100。2小節ずつ)
ex03-速さと刻みの間隔 / ex04-速さと刻みの音: 16分音符の間隔は、曲が速いほど短くなる(四分音符 = 80、100、130、160。2小節ずつ。計算)
ex05-ファンキー・ドラマーの配置: ドラムだけの8小節で、16か所のそれぞれを何小節で叩いたか。Ainsworth 2025 の Figure 24(Rowan Oliver の採譜、CC BY)を数えた
ex06-重ねる手順 / ex07-重ねる手順の音: 今回のために作った型。刻み → 2・4拍目 → バスドラム → ゴーストノート(四分音符 = 100。2小節ずつ)
ex08-ゴーストノートの音: 同じ型の弱い音を、強い音と同じ大きさ → 小さくする → なくす(4小節ずつ)
ex09-1拍目にそろう / ex10-1拍目にそろう音: ドラム → ベース → ギター → 管楽器(4小節ずつ)
ex11-16分音符の揺れ / ex12-16分音符の揺れの音: 16分音符2つの比 1:1 → 1.2:1 → 1.6:1(4小節ずつ)
ex13-16ビートの年表
音は合成で、曲の引用ではない。12平均律。
使い方: python s3_4_lecture.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from stage3_overview import DARK, GRAY, RED, finish, plt, start

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, PURPLE, LIGHT = "#e08a00", "#2f8f4e", "#7a4fb0", "#f3b9b9"
SYL = ["タ", "カ", "タ", "カ"]


def save(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def cells(ax, x, y, w, n, h, colors, texts=None, fs=11, gap=0.04):
    """横幅 w を n 等分して塗る。colors は n 個の色(None は空のます)"""
    for i in range(n):
        c = colors[i]
        ax.add_patch(Rectangle((x + w / n * i + gap, y), w / n - 2 * gap, h, facecolor=c or "white", edgecolor=GRAY if not c else c, lw=1))
        if texts and texts[i]:
            ax.text(x + w / n * (i + 0.5), y + h / 2, texts[i], ha="center", va="center", color="white" if c else "#444", fontsize=fs)


def beats(ax, x, w, y0, y1, ytext, n=4):
    for b in range(n + 1):
        ax.plot([x + w / n * b] * 2, [y0, y1], color="#000", lw=1.5 if b in (0, n) else 1)
        if b < n:
            ax.text(x + w / n * b + 0.08, ytext, str(b + 1), fontsize=13, color="#444")


# ---- ex00 ----
fig, ax = start("16ビート", "今回　1拍を、4つに細かく分ける")
L, W = 3.0, 12.4
for y, n, lab in ((2.7, 2, "8ビート\n1拍を2つに"), (1.5, 4, "16ビート\n1拍を4つに")):
    ax.text(L - 0.15, y + 0.35, lab, ha="right", va="center", fontsize=12)
    cells(ax, L, y, W, 4 * n, 0.7, [DARK if i % n == 0 else RED if n == 2 else (ORANGE if i % 2 else RED) for i in range(4 * n)],
          [str(i + 1) for i in range(4 * n)], 12)
beats(ax, L, W, 1.4, 3.5, 3.62)
ax.text(L + W / 2, 0.75, "拍の速さは同じ。音を置ける場所が、1小節に8か所から16か所へ増える", ha="center", fontsize=13)
finish(fig, ax, out)

# ---- ex01 ----
fig, ax = plt.subplots(figsize=(13, 5.6))
for i, (n, lab, note) in enumerate(((1, "四分音符", "1拍に1つ。1小節に4か所"), (2, "8分音符", "1拍に2つ。1小節に8か所"), (4, "16分音符", "1拍に4つ。1小節に16か所"))):
    y = 3.7 - i * 1.4
    ax.text(-0.2, y + 0.35, lab, ha="right", va="center", fontsize=13, fontweight="bold")
    tx = {1: ["タ"] * 4, 2: ["タ", "タ"] * 4, 4: SYL * 4}[n]
    cells(ax, 0, y, 12, 4 * n, 0.7, [DARK if j % n == 0 else RED if j % (n // 2 or 1) == 0 else ORANGE for j in range(4 * n)], tx, 12)
    ax.text(12.2, y + 0.35, note, va="center", fontsize=11.5)
beats(ax, 0, 12, 0.8, 4.6, 4.72)
ax.text(0, 0.35, "青 = 拍の頭　赤 = 裏(8分音符の、2つ目の音)　橙 = 16分音符で増えた場所", fontsize=11.5)
save(fig, ax, (-1.7, 16.0), (0.1, 5.2), "ex01-刻みの細かさ")

# ---- ex03 ----
fig, ax = plt.subplots(figsize=(13, 5.8))
ax.text(0, 5.65, "1拍を4つに分けたときの、1つ分の時間(ミリ秒)。横の長さは、実際の時間に合わせた(計算)", fontsize=11.5)
for i, bpm in enumerate((80, 100, 130, 160)):
    ms, y = 60000 / bpm, 4.5 - i * 1.1
    ax.text(-0.15, y + 0.3, f"四分音符 = {bpm}", ha="right", va="center", fontsize=12)
    cells(ax, 0, y, ms / 75, 4, 0.6, [DARK, ORANGE, RED, ORANGE], [f"{ms / 4:.0f}"] * 4, 12, 0.03)
    ax.text(ms / 75 + 0.2, y + 0.3, {100: "「ファンキー・ドラマー」は約101", 160: "「ワン・オクロック・ジャンプ」は約166"}.get(bpm, ""), va="center", fontsize=11.5)
ax.text(0, 0.6, "曲が遅いほど、1つ分の時間が長い。その分、細かい場所に音を置ける", fontsize=12.5)
save(fig, ax, (-2.1, 13), (0.3, 6.0), "ex03-速さと刻みの間隔")

# ---- ex05 ---- 8小節のうち、その場所で鳴らした小節の数
SN = {4: 8, 12: 8}
GH = {7: 8, 9: 8, 11: 8, 15: 7}
KI = {0: 8, 2: 8, 5: 1, 8: 5, 10: 8, 13: 8, 15: 1}
OH = {4: 0, 5: 8, 7: 2, 12: 2, 13: 8}
fig, ax = plt.subplots(figsize=(14.5, 6.6))
ROWS = [("ハイハット\n(1つずつ細かく)", {i: 8 for i in range(16)}, ORANGE), ("ハイハットを\n開いた所", OH, PURPLE), ("スネア\n(強い音)", SN, RED), ("スネア\n(ゴーストノート)", GH, "#e88a8a"), ("バスドラム", KI, DARK)]
for r, (lab, d, c) in enumerate(ROWS):
    y = 4.6 - r * 0.95
    ax.text(-0.2, y + 0.35, lab, ha="right", va="center", fontsize=11, linespacing=1.3)
    for i in range(16):
        k = d.get(i, 0)
        ax.add_patch(Rectangle((i + 0.04, y), 0.92, 0.7, facecolor="white", edgecolor=GRAY))
        if k:
            ax.add_patch(Rectangle((i + 0.04, y), 0.92, 0.7, facecolor=c, alpha=0.25 + 0.75 * k / 8))
            ax.text(i + 0.5, y + 0.35, str(k), ha="center", va="center", fontsize=12, color="white" if k > 3 else "#333")
beats(ax, 0, 16, 0.7, 5.4, 5.5)
ax.text(0, 0.3, "数字は、8小節のうち、その場所で鳴らした小節の数。ゴーストノートは、強いスネアの間の細かい場所にある", fontsize=11.5)
ax.text(0, -0.1, "採譜: Rowan Oliver。Ainsworth(2025)の Figure 24(CC BY)から数えた。ゴーストノートは、小さく連打する音(プレスロール)を含む。最後の列の7は、記号のない1小節を含む", fontsize=9.5, color="#555")
save(fig, ax, (-2.3, 16.1), (-0.3, 6.0), "ex05-ファンキー・ドラマーの配置")

# ---- 今回のための型(代表曲とは違う配置) ----
K, S, G = [0, 3, 10], [4, 12], [5, 9, 15]  # G は、8分音符では置けない場所だけ


def lane(ax, y, label, hits, c, texts=None, h=0.7, light=()):
    ax.text(-0.2, y + h / 2, label, ha="right", va="center", fontsize=12, linespacing=1.3)
    cells(ax, 0, y, 16, 16, h, [(LIGHT if i in light else c) if i in hits else None for i in range(16)], texts, 11)


fig, ax = plt.subplots(figsize=(14, 6.8))
for y, t, lab, hits, c in ((5.0, "手順1 ハイハットが、16か所すべてを刻む", "ハイハット", range(16), ORANGE), (3.6, "手順2 スネアが、2拍目と4拍目を強く鳴らす(バックビート)", "スネア", S, RED),
                           (2.2, "手順3 バスドラムを置く。1拍目は必ず鳴らし、ほかは細かい場所にも置く", "バスドラム", K, DARK), (0.8, "手順4 スネアを、ごく小さく足す(ゴーストノート)", "スネア\n(小さい音)", G, "#e88a8a")):
    lane(ax, y, lab, hits, c)
    ax.text(0, y + 0.88, t, fontsize=11.5, bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=5)
beats(ax, 0, 16, 0.7, 5.75, 6.2)
save(fig, ax, (-2.0, 16.1), (0.5, 6.7), "ex06-重ねる手順")

# ---- ex09 ----
# 1拍目のほかは、どの楽器も重ならないように置く
BASS = {0: (0, 1.6), 5: (0, 0.8), 7: (3, 1.4), 14: (-2, 1.4)}
GTR, HORN = [0, 2, 6, 8, 11, 15], [0, 9, 13]
fig, ax = plt.subplots(figsize=(14, 6.4))
for y, lab, hits, c in ((4.7, "管楽器", HORN, PURPLE), (3.7, "ギター", GTR, GREEN), (2.7, "ベース", BASS, "#3a3a3a"), (1.7, "スネア", S, RED), (0.7, "バスドラム", K, DARK)):
    lane(ax, y, lab, hits, c)
beats(ax, 0, 16, 0.6, 5.5, 5.62)
ax.add_patch(Rectangle((0, 0.55), 1, 5.0, fill=False, edgecolor=RED, lw=3.5, zorder=6))
ax.text(1.2, 5.95, "1拍目(the one): スネアのほかは、全員がそろう", fontsize=13, color=RED, fontweight="bold")
ax.text(0, 0.1, "1拍目のあとは、楽器ごとに違う場所で鳴る。スネアは、バックビート(2拍目と4拍目)のまま変わらない", fontsize=12)
save(fig, ax, (-1.6, 16.1), (-0.1, 6.4), "ex09-1拍目にそろう")

# ---- ex11 ----
fig, ax = plt.subplots(figsize=(13, 5.0))
DATA = [("ファンキー・ドラマー", 1.07, "ほとんど感じ取れない", DARK), ("シシー・ストラット(ミーターズ)", 1.3, "かろうじて感じ取れる", ORANGE),
        ("ファンキー・プレジデント", 1.6, "はっきり感じ取れる", RED), ("(比べる目安) 3連符の揺れ", 2.0, "前回の2対1", "#999")]
for i, (lab, r, note, c) in enumerate(DATA):
    y = 4.3 - i * 0.95
    ax.text(-0.15, y + 0.3, lab, ha="right", va="center", fontsize=12)
    s = r / (1 + r)
    ax.add_patch(Rectangle((0.03, y), 6 * s - 0.06, 0.6, facecolor=DARK))
    ax.add_patch(Rectangle((6 * s + 0.03, y), 6 * (1 - s) - 0.06, 0.6, facecolor=ORANGE))
    ax.text(6.2, y + 0.3, f"{r:g} : 1", va="center", fontsize=14, fontweight="bold")
    ax.text(7.7, y + 0.3, note, va="center", fontsize=11.5)
ax.plot([3, 3], [1.35, 5.0], color=RED, lw=1.3, ls="--")
ax.text(3, 5.1, "真ん中", ha="center", fontsize=10.5, color=RED)
ax.text(0, 0.9, "8分音符1つ分を、2つの16分音符に分けた長さの比。測定は Ainsworth(2025)", fontsize=11)
save(fig, ax, (-5.0, 11.2), (0.7, 5.5), "ex11-16分音符の揺れ")

# ---- ex13 ----
EV = [("1940〜50年代", "ニューオーリンズの R&B。ロックンロールの初めの曲も、多くは跳ねる刻み(1拍を3つに分ける)"), ("1960年代", "均等な8分音符が、ロックで普通になる。これが、16分音符へ細かく分ける土台になる"),
      ("1965年", "ジェームス・ブラウン「パパのニュー・バッグ」。1拍目を強く押し出す"), ("1967年", "同「コールド・スウェット」。初めの本格的なファンクとも言われる"),
      ("1969年", "「ファンキー・ドラマー」を録音。ドラムはクライド・スタブルフィールド。翌年に発売"), ("1986年", "ドラムだけの8小節が、ヒップホップの曲に切り取って使われ始める"), ("2017、2025年", "録音を測り、16分音符のわずかな揺れを調べた研究が出る")]
fig, ax = plt.subplots(figsize=(14, 6))
ax.plot([0, 0], [-6.4, 0.4], color="#444", lw=2)
for i, (y, t) in enumerate(EV):
    c = RED if y == "1969年" else DARK
    ax.plot(0, -i, "o", color=c, ms=9)
    ax.text(-0.25, -i, y, ha="right", va="center", fontsize=12, color=c, fontweight="bold")
    ax.text(0.25, -i, t, va="center", fontsize=12, color=c if c == RED else "#222")
save(fig, ax, (-2.2, 11.5), (-6.6, 0.6), "ex13-16ビートの年表")

# ==== 音 ====
B = 100


def pos(i, r=1.0):
    """16分音符の位置(拍)。r は、8分音符1つ分の中の、長い音と短い音の比"""
    return i // 2 / 2 + (0.5 * r / (1 + r) if i % 2 else 0)


def drum(t, bar, hat=True, snare=True, kick=True, ghost=0.13, r=1.0):
    for i in range(16):
        at = bar * 4 + pos(i, r)
        if hat:
            t.add(HAT, at, 0.3 if i % 4 == 0 else 0.2)
        if snare and i in S:
            t.add(SNARE, at, 0.8)
        if ghost and i in G:
            t.add(SNARE, at, ghost)
        if kick and i in K:
            t.add(KICK, at, 1.0 if i == 0 else 0.8)


t = Track(B)
for k, n in enumerate((1, 2, 4)):
    for i in range(8 * n):
        t.add(HAT, k * 9 + i / n, 0.5 if i % n == 0 else 0.3)
        if i % n == 0:
            t.add(KICK, k * 9 + i / n, 0.5)
t.save(f"{out}/ex02-刻みの細かさの音.wav")

t, at = Track(100), 0.0  # 速さが変わるので、100 の拍に直して置く
for bpm in (80, 100, 130, 160):
    for i in range(32):
        a = at + i / 4 * 100 / bpm
        t.add(HAT, a, 0.45 if i % 4 == 0 else 0.3)
        if i % 8 == 0:
            t.add(KICK, a, 0.8)
        if i % 8 == 4:
            t.add(SNARE, a, 0.6)
    print("ex04", bpm, round(at * 0.6, 1))
    at += 8 * 100 / bpm + 1
t.save(f"{out}/ex04-速さと刻みの音.wav")

t = Track(B)
for bar in range(8):
    drum(t, bar, snare=bar >= 2, kick=bar >= 4, ghost=0.13 if bar >= 6 else 0)
t.save(f"{out}/ex07-重ねる手順の音.wav")

t = Track(B)
for k, g in enumerate((0.8, 0.13, 0)):
    for bar in range(4):
        drum(t, k * 4.25 + bar, ghost=g)
t.save(f"{out}/ex08-ゴーストノートの音.wav")

t = Track(B)
for bar in range(16):
    drum(t, bar, ghost=0)
    if bar >= 4:
        for i, (n, d) in BASS.items():
            t.add(pluck(hz(n - 24), d * 0.15), bar * 4 + i / 4, 0.75 if i == 0 else 0.55)
    if bar >= 8:
        for i in GTR:
            for n in (4, 10, 14):  # ミ、シ♭、レ(C9 の一部)
                t.add(pluck(hz(n), 0.05), bar * 4 + i / 4, 0.16 if i == 0 else 0.1)
    if bar >= 12:
        for i in HORN:
            for n in (0, 4, 10):
                t.add(pluck(hz(n + 12), 0.12), bar * 4 + i / 4, 0.22 if i == 0 else 0.13)
t.save(f"{out}/ex10-1拍目にそろう音.wav")

t = Track(B)
for k, r in enumerate((1, 1.2, 1.6)):
    for bar in range(4):
        drum(t, k * 4.25 + bar, r=r)
t.save(f"{out}/ex12-16分音符の揺れの音.wav")
