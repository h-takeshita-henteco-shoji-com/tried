"""段階3-3(#212)の座学の補い: クラシックで、音の位置をずらす4つの弾き方。

ex14-クラシックのずらし方: 伴奏と旋律の、音の始まる位置を並べる。点線は、均等な拍の位置
ex15-クラシックのずらし方の音: 1 ノート・イネガル(均等 → 2対1)、2 ウィンナ・ワルツ(均等 → 2拍目を早く)、3 伴奏は一定で旋律だけずらす、4 両方を伸び縮みさせる
ずらす量は、聴いて分かるように大きめに決めた例。旋律はこの回のために作った。曲の引用ではない。12平均律
使い方: python s3_3_classical.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import Track, hz, pluck
from stage3_overview import DARK, GRAY, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
EVEN8 = [i / 2 for i in range(8)]
INEG = [b + d for b in range(4) for d in (0, 2 / 3)]
W_EVEN, W_VIE = [0, 1, 2], [0, 0.8, 2]
LAG = [0.18, 0.2, 0.2, 0.16, 0.08, 0, -0.06, 0]           # 旋律の、8分音符ごとの遅れ(拍の数。負は早い)
WARP = [0, 0.9, 1.75, 2.7, 4.0]                             # 1〜5拍目の頭の位置。2・3拍目で速く、4拍目でゆっくり


def warp(p):
    i = min(int(p), 3)
    return WARP[i] + (p - i) * (WARP[i + 1] - WARP[i])


# (題, 拍の数, 旋律の位置, 伴奏の位置, 右の説明)
ROWS = [("1　ノート・イネガル(1700年ごろのフランス)", 4, INEG, [0, 1, 2, 3], "拍は一定。\n旋律の裏だけが遅い\n→ スウィングと同じ"),
        ("2　ウィンナ・ワルツ", 6, None, [b * 3 + p for b in range(2) for p in W_VIE], "3拍のうち、\n2拍目だけが早い\n→ 拍そのものが不揃い"),
        ("3　古い形のルバート(モーツァルトの手紙など)", 4, [p + d for p, d in zip(EVEN8, LAG)], [0, 1, 2, 3], "左手は一定。\n右手だけが遅れ、追いつく\n→ ジャズの独奏に似ている"),
        ("4　今よく使う形のルバート", 4, [warp(p) for p in EVEN8], WARP[:4], "両手とも、速くなり、\n遅くなる\n→ 拍そのものが伸び縮み")]
fig, ax = plt.subplots(figsize=(14, 8.6))
for i, (title, n, mel, acc, note) in enumerate(ROWS):
    y, u = 6.6 - i * 2.1, 9 / n
    ax.text(0, y + 1.42, title, fontsize=13, fontweight="bold")
    for b in range(n + 1):
        ax.plot([b * u] * 2, [y - 0.1, y + 1.3], color="#888", lw=1.1, ls="--", zorder=0)
    rows = ([("旋律", mel, RED, EVEN8, y + 0.7)] if mel else []) + [("伴奏", acc, DARK, list(range(n)), y)]
    for lab, pos, c, grid, yy in rows:
        ax.add_patch(Rectangle((0, yy), 9, 0.5, facecolor="none", edgecolor=GRAY))
        ax.text(-0.15, yy + 0.25, lab, ha="right", va="center", fontsize=11.5)
        for p, g in zip(pos, grid):
            moved = abs(p - g) > 0.01
            ax.add_patch(Rectangle((p * u, yy + 0.04), 0.13, 0.42, facecolor=c, alpha=1 if moved or g == int(g) else 0.75))
            if moved:
                ax.annotate("", xy=(p * u + 0.02, yy + 0.25), xytext=(g * u, yy + 0.25), arrowprops=dict(arrowstyle="->", color="#333", lw=1.3))
    ax.text(9.35, y + 0.6, note, va="center", fontsize=12, linespacing=1.6)
ax.text(0, -0.1, "点線 = 均等な拍の位置　縦の棒 = 音の始まり　矢印 = 均等な位置からのずれ。ずれの量は、見やすく大きくした例", fontsize=11)
ax.set_xlim(-0.9, 13.4)
ax.set_ylim(-0.3, 8.5)
ax.axis("off")
fig.savefig(f"{out}/ex14-クラシックのずらし方.png", dpi=150, bbox_inches="tight")
plt.close(fig)

MEL = [0, 2, 4, 5, 7, 5, 4, 2, 4, 5, 7, 9, 11, 9, 7, 5]     # 音階の隣へ進む旋律
CHORDS = [(-12, 4, 7), (-17, 2, 5)]                         # 1小節ごとの伴奏(低い音, 和音)
t, at, marks = Track(60), 0.0, []


def phrase(bt, mel_f, acc_f, bars=2):
    """2小節を鳴らす。mel_f と acc_f は、小節の中の位置(拍)を、実際の位置に移す"""
    global at
    for bar in range(bars):
        low, *up = CHORDS[bar % 2]
        for b in range(4):
            for n in ([low] if b % 2 == 0 else [u - 12 for u in up]):
                t.add(pluck(hz(n), bt * 0.8), at + acc_f(b) * bt, 0.4 if b % 2 == 0 else 0.22)
        for e in range(8):
            t.add(pluck(hz(MEL[bar % 2 * 8 + e] + 12), bt * 0.45), at + mel_f(e) * bt, 0.4)
        at += 4 * bt


def rest(sec=1.0):
    global at
    at += sec


same = lambda b: b
BT = 60 / 84
marks.append(at); phrase(BT, lambda e: EVEN8[e], same); phrase(BT, lambda e: INEG[e], same); rest()
marks.append(at)
w = 60 / 170
for shape in (W_EVEN, W_VIE):
    for bar in range(6):
        low = (-12, -17)[bar // 2 % 2]
        up = ((4, 7), (2, 5))[bar // 2 % 2]
        t.add(pluck(hz(low), w), at, 0.6)
        for p in shape[1:]:
            for n in up:
                t.add(pluck(hz(n), w * 0.5), at + p * w, 0.28)
        at += 3 * w
    rest(0.5)
rest(0.5)
marks.append(at); phrase(BT, lambda e: EVEN8[e] + LAG[e], same); rest()
marks.append(at); phrase(BT, lambda e: warp(EVEN8[e]), warp); rest()
t.add(pluck(hz(0), 1), at - 1, 0.35)
t.save(f"{out}/ex15-クラシックのずらし方の音.wav")
print([f"{int(m) // 60}:{int(m) % 60:02d}" for m in marks])
