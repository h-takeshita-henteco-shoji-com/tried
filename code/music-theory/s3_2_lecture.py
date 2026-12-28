"""段階3-2(#211)の座学: バックビート、8ビートの組み立て、均等な8分音符と跳ねる8分音符、年表。

ex01-拍の強さとバックビート: 4/4拍子の位置ごとの強さ → 1と3を叩く → 2と4を叩く(バックビート)
ex02-バックビートの音: ベースと手前の刻みは同じまま、スネアを1と3に4小節 → 2と4に4小節
ex03-8ビートの組み立て: ハイハット → +バスドラム → +スネア を升目で重ねる
ex04-8ビートの組み立ての音: ex03 の3段を2小節ずつ、最後の形だけ4小節
ex05-均等と跳ねる: 1拍を2等分した8分音符と、3等分して2つ分と1つ分にした8分音符。重ねると裏の位置だけがずれる
ex06-均等と跳ねるの音: 均等だけ → 跳ねるだけ → ドラムが跳ねてギターが均等(2つを同時に)
ex07-バックビートの年表
速さは四分音符 = 120。ドラムと弦の音は合成で、曲の引用ではない。12平均律。
使い方: python s3_2_lecture.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, DARK, RED, GRAY, ORANGE = "#9ecbff", "#4a7fd6", "#d00000", "#cccccc", "#e08a00"
COUNT = ["1", "と", "2", "と", "3", "と", "4", "と"]
STRENGTH = [4, 1, 2, 1, 3, 1, 2, 1]


def row(ax, y, label, hits, color, n=8):
    """1小節を n 個の升目に分け、hits の升目を塗る。横幅はいつも 8"""
    w = 8 / n
    for p in range(n):
        ax.add_patch(Rectangle((p * w, y), w, 0.6, facecolor=color if p in hits else "white", edgecolor=GRAY))
    for b in range(1, 4):
        ax.plot([b * 2] * 2, [y, y + 0.6], color="#888", lw=1)
    for b in (0, 8):
        ax.plot([b, b], [y - 0.08, y + 0.68], color="#000", lw=2)
    ax.text(-0.25, y + 0.3, label, ha="right", va="center", fontsize=11)


def finish(fig, ax, xlim, ylim, name):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---- ex01 ----
fig, ax = plt.subplots(figsize=(11, 6))
ax.text(0, 6.3, "手順1 4/4拍子の、位置ごとの強さ(棒が高いほど強い。数字が強さ)", fontsize=11)
for p in range(8):
    h = STRENGTH[p] * 0.35
    ax.add_patch(Rectangle((p + 0.2, 4.4), 0.6, h, facecolor=DARK if p % 2 == 0 else BLUE))
    ax.text(p + 0.5, 4.4 + h + 0.06, str(STRENGTH[p]), ha="center", fontsize=10)
    ax.text(p + 0.5, 4.1, COUNT[p], ha="center", fontsize=11, color="#444")
ax.text(0, 3.45, "手順2 強い拍(1と3)を叩く。叩く位置と、拍子の強い位置が同じ", fontsize=11)
row(ax, 2.6, "スネア", [0, 4], DARK)
ax.text(0, 1.95, "手順3 弱い拍(2と4)を叩く = バックビート。拍子の弱い位置が、大きく鳴る", fontsize=11)
row(ax, 1.1, "スネア", [2, 6], RED)
ax.text(4, 0.45, "拍子の強い位置(1と3)は変わらない。叩いて大きくする位置だけを、1と3から2と4へ移す", ha="center", fontsize=10)
finish(fig, ax, (-1.6, 8.3), (0.2, 6.7), "ex01-拍の強さとバックビート")

# ---- ex03 ----
LAYERS = [("ハイハット", list(range(8)), BLUE), ("バスドラム", [0, 4], DARK), ("スネア", [2, 6], RED)]
fig, ax = plt.subplots(figsize=(11, 7))
y = 7.4
for p in range(8):
    ax.text(p + 0.5, 8.65, COUNT[p], ha="center", fontsize=11, color="#444")
for k, title in enumerate(["手順1 ハイハットで、8分音符を刻む(1小節に8回)", "手順2 バスドラムを、1と3に足す(強い拍を支える)",
                           "手順3 スネアを、2と4に足す(バックビート)"]):
    ax.text(0, y + 0.72, title, fontsize=11)
    for lab, hits, c in LAYERS[:k + 1]:
        row(ax, y, lab, hits, c)
        y -= 0.62
    y -= 0.85
finish(fig, ax, (-1.8, 8.3), (y + 0.6, 9.0), "ex03-8ビートの組み立て")

# ---- ex05 ----
fig, ax = plt.subplots(figsize=(11, 5.2))
for b in range(4):
    ax.text(b * 2 + 0.05, 5.0, str(b + 1), fontsize=11, color="#444")
ax.text(0, 4.55, "均等な8分音符: 1拍を2つに等しく分ける(長さは 1 : 1)", fontsize=11)
row(ax, 3.7, "均等", [], BLUE, n=8)
ax.text(0, 2.95, "跳ねる8分音符: 1拍を3つに等しく分け、2つ分と1つ分で弾く(長さは 2 : 1)", fontsize=11)
row(ax, 2.1, "跳ねる", [], BLUE, n=12)
for b in range(4):
    for yy, r in ((3.7, 0.5), (2.1, 2 / 3)):
        ax.add_patch(Rectangle((b * 2 + 0.04, yy + 0.1), 2 * r - 0.08, 0.4, facecolor=DARK))
        ax.add_patch(Rectangle((b * 2 + 2 * r + 0.04, yy + 0.1), 2 * (1 - r) - 0.08, 0.4, facecolor=RED if r == 0.5 else ORANGE))
ax.text(0, 1.35, "同時に鳴らすと: 拍の頭はそろい、裏の始まりだけがずれる", fontsize=11)
row(ax, 0.5, "重ねる", [], BLUE, n=12)
for b in range(4):
    ax.plot([b * 2] * 2, [0.45, 1.15], color=DARK, lw=4)
    ax.plot([b * 2 + 1] * 2, [0.45, 1.15], color=RED, lw=2.5)
    ax.plot([b * 2 + 4 / 3] * 2, [0.45, 1.15], color=ORANGE, lw=2.5)
ax.text(4, 0.0, "青 = 拍の頭(そろう)　赤 = 均等な裏　橙 = 跳ねる裏(1拍の6分の1だけ、遅い)", ha="center", fontsize=10)
finish(fig, ax, (-1.4, 8.3), (-0.3, 5.4), "ex05-均等と跳ねる")

# ---- ex07 ----
EV = [(1926, "1926年", "ゴスペルの録音。一貫したバックビートの早い例とされる"),
      (1938, "1938年", "「ロール・エム・ピート」(ピート・ジョンソン、ビッグ・ジョー・ターナー)。手拍子のバックビート"),
      (1948, "1948年", "「グッド・ロッキン・トゥナイト」(ワイノニー・ハリス)。最初から最後までバックビート"),
      (1949, "1949年", "「ザ・ファット・マン」(ファッツ・ドミノ)を録音。ドラムはアール・パーマー"),
      (1951, "1951年", "DJ のアラン・フリードが、ラジオで「ロックンロール」という言葉を広め始める"),
      (1954, "1954年", "「ロック・アラウンド・ザ・クロック」(ビル・ヘイリー)を録音"),
      (1958, "1958年", "「ジョニー・B.グッド」(チャック・ベリー)。均等なギターと、跳ねるドラム"),
      (1964, "1964年", "ビートルズがアメリカに登場。このころには、均等な8分音符がロックの中心になる")]
fig, ax = plt.subplots(figsize=(12, 5.6))
ax.plot([1922, 1967], [0, 0], color="#333", lw=2)
for i, (x, yr, txt) in enumerate(EV):
    yy = (len(EV) - i) * 0.55
    ax.plot([x, x], [0, yy], color=GRAY, lw=1)
    ax.plot(x, 0, "o", color=RED if x == 1958 else DARK, ms=6)
    ax.text(x + 0.4, yy, f"{yr}　{txt}", fontsize=10, va="center", color=RED if x == 1958 else "#000",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
for x in range(1930, 1970, 10):
    ax.text(x, -0.35, f"{x}", ha="center", fontsize=9, color="#666")
finish(fig, ax, (1921, 2004), (-0.6, 4.9), "ex07-バックビートの年表")

# ---- 音 ----
BASS = [0, 0, -5, 0]  # 1小節ごとのベース(ド ド ソ ド)

t = Track(120)
at = 0
for snare in ((0, 2), (1, 3)):
    for bar in range(4):
        for b in range(4):
            t.add(HAT, at + b, 0.22)
            t.add(pluck(hz(BASS[bar] - 24), 0.45), at + b, 0.5 if b == 0 else 0.3)
        for b in snare:
            t.add(SNARE, at + b, 0.6)
        at += 4
    at += 2
t.save(f"{out}/ex02-バックビートの音.wav")

t = Track(120)
at = 0
for k, bars in ((1, 2), (2, 2), (3, 4)):
    for bar in range(bars):
        for e in range(8):
            t.add(HAT, at + e / 2, 0.3 if e % 2 == 0 else 0.18)
        if k >= 2:
            for b in (0, 2):
                t.add(KICK, at + b, 0.9)
        if k >= 3:
            for b in (1, 3):
                t.add(SNARE, at + b, 0.55)
        at += 4
t.save(f"{out}/ex04-8ビートの組み立ての音.wav")

RIFF = [0, 0, 4, 4, 7, 7, 9, 7]  # ド ド ミ ミ ソ ソ ラ ソ(この回のために作った、和音の音を上る形)
t = Track(120)
at = 0
for drum, guitar in ((0.5, 0.5), (2 / 3, 2 / 3), (2 / 3, 0.5)):
    for bar in range(4):
        for b in range(4):
            t.add(HAT, at + b, 0.3)
            t.add(HAT, at + b + drum, 0.26)
            t.add(KICK if b % 2 == 0 else SNARE, at + b, 0.8 if b % 2 == 0 else 0.5)
            t.add(pluck(hz(RIFF[b * 2] - 12), 0.18), at + b, 0.5)
            t.add(pluck(hz(RIFF[b * 2 + 1] - 12), 0.14), at + b + guitar, 0.5)
        at += 4
    at += 2
t.save(f"{out}/ex06-均等と跳ねるの音.wav")
