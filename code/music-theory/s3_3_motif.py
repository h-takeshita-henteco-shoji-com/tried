"""段階3-3(#212)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、スウィングの比を変えて聴き比べる。

4/4拍子、12小節のブルース(C F7 C C7 | F7 F7 C C | G7 F7 C C)。モチーフは8分音符8つで1小節。和音に合わせて4度上(F7)と5度上(G7)に移す。
4・8・12小節目は、長い音で休む。和音と移し方は Claude が決めた。旋律の高さ、和音、ベース、ギターは全案で同じで、分け方だけを変える。
元の形 1:1(均等)
案A 2:1 で通す: ハイハットも旋律も、3連符の揺れ
案B 独奏の頭を遅らせる: ハイハットは 2:1。旋律は、拍の頭だけを30ミリ秒遅らせ、裏をハイハットにそろえる(旋律の比は約 1.4:1)
案C 比を途中で変える: 1〜4小節目 1:1、5〜8小節目 1.3:1、9〜12小節目 2:1
ex16-モチーフの楽譜、ex17-3つの案の比(図)、ex18-3つの案の音(元の形 → 案A → 案B → 案C)。四分音符 = 160、12平均律
使い方: python s3_3_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle
from music21 import clef, expressions, harmony, layout, meter, note, stream

from drums import HAT, Track, hz, pluck
from score import export
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BPM, LATE = 160, 0.03
BEAT = 60 / BPM
ORANGE, GREEN = "#e08a00", "#2f8f4e"
MOTIF = [0, 7, 5, 4, 2, 5, 4, 7]
NAMES = ["C", "F7", "C", "C7", "F7", "F7", "C", "C", "G7", "F7", "C", "C"]
UP = {"C": 0, "C7": 0, "F7": 5, "G7": 7}
LONG = {3: 7, 7: 4, 11: 0}  # 4・8・12小節目の長い音(ソ、ミ、ド)
WALK = {"C": (-24, -20, -17, -15), "C7": (-24, -20, -17, -14), "F7": (-19, -15, -12, -9), "G7": (-17, -13, -10, -7)}
GTR = {"C": (4, 7, 9), "C7": (4, 7, 10), "F7": (3, 5, 9), "G7": (2, 5, 11)}
EVEN, SOFT, TRI = 1 / 2, 1.3 / 2.3, 2 / 3
PLANS = [("元の形", [EVEN] * 12, 0), ("案A", [TRI] * 12, 0), ("案B", [TRI] * 12, LATE), ("案C", [EVEN] * 4 + [SOFT] * 4 + [TRI] * 4, 0)]

# ---- 楽譜 ----
part = stream.Part()
for i, name in enumerate(NAMES):
    m = stream.Measure(number=i + 1)
    if i == 0:
        m.append(clef.TrebleClef())
        m.append(meter.TimeSignature("4/4"))
        tx = expressions.TextExpression("Swing(比は案ごとに変える)")
        tx.placement = "above"
        m.insert(0, tx)
    elif i % 4 == 0:
        m.insert(0, layout.SystemLayout(isNew=True))
    if i == 0 or NAMES[i - 1] != name:
        m.insert(0, harmony.ChordSymbol(name))
    if i in LONG:
        m.insert(0, note.Note(60 + LONG[i], quarterLength=3))
        m.insert(3, note.Rest(quarterLength=1))
    else:
        for j, x in enumerate(MOTIF):
            n = note.Note(60 + x + UP[name], quarterLength=0.5)
            if n.pitch.name == "A#":
                n.pitch = n.pitch.getEnharmonic()
            m.insert(j / 2, n)
    seen = set()  # 臨時記号は、小節の中で最初の1回だけ出す。全部決めておくと、music21 が要らないナチュラルを足さない
    for n in m.getElementsByClass(note.Note):
        if n.pitch.accidental is not None and n.pitch.accidental.name == "natural":
            n.pitch.accidental = None  # 数字から作った音には、ナチュラルが付いている
        if n.pitch.accidental is not None:
            n.pitch.accidental.displayStatus = n.pitch.nameWithOctave not in seen
            seen.add(n.pitch.nameWithOctave)
    part.append(m)
print([str(p).split("/")[-1] for p in export(stream.Score([part]), f"{out}/ex16-モチーフの楽譜", title="モチーフで作る、12小節のブルース(旋律は全案で同じ)")])

# ---- 図 ----
fig, ax = plt.subplots(figsize=(14, 8.2))


def beat(x, y, w, share, late, c, h=0.5):
    d = late / BEAT * w
    for x0, x1, al in ((x + d, x + w * share, 1), (x + w * share, x + w + d, 0.5)):
        ax.add_patch(Rectangle((x0 + 0.03, y), x1 - x0 - 0.06, h, facecolor=c, alpha=al))


ROWS = [("元の形", "1 : 1 で通す", [("1〜12小節目", EVEN, 0, "1 : 1")]),
        ("案A", "2 : 1 で通す。旋律も、ハイハットも、3連符の揺れ", [("1〜12小節目", TRI, 0, "2 : 1")]),
        ("案B", "ハイハットは 2 : 1。旋律は、拍の頭だけを30ミリ秒遅らせる", [("1〜12小節目", TRI, LATE, "旋律 1.4 : 1\nハイハット 2 : 1")]),
        ("案C", "4小節ごとに、比を大きくする", [("1〜4小節目", EVEN, 0, "1 : 1"), ("5〜8小節目", SOFT, 0, "1.3 : 1"), ("9〜12小節目", TRI, 0, "2 : 1")])]
ax.text(0, 8.75, "1拍の分け方。緑 = 旋律　橙 = ハイハット(濃い色が拍の頭、薄い色が裏)", fontsize=12)
for i, (name, memo, cells) in enumerate(ROWS):
    y = 6.6 - i * 2.05
    ax.text(0, y + 1.35, f"{name}　{memo}", fontsize=13, fontweight="bold")
    for k, (bars, share, late, txt) in enumerate(cells):
        x = k * 4.5
        beat(x, y + 0.55, 3, share, late, GREEN)
        beat(x, y, 3, share, 0, ORANGE)
        for e in (0, 3):
            ax.plot([x + e] * 2, [y - 0.08, y + 1.13], color="#000", lw=1.4)
        ax.plot([x + 1.5] * 2, [y - 0.08, y + 1.13], color=RED, lw=1, ls="--")
        ax.text(x + 3.35, y + 0.75, txt, va="center", fontsize=12.5, color=DARK, fontweight="bold")
        ax.text(x + 3.35, y + 0.1, bars, va="center", fontsize=10.5, color="#555")
ax.text(0, -0.05, "赤い点線 = 1拍の真ん中。四分音符 = 160(1拍 = 375ミリ秒)で計算", fontsize=11)
ax.set_xlim(-0.2, 13.6)
ax.set_ylim(-0.3, 9.2)
ax.axis("off")
fig.savefig(f"{out}/ex17-3つの案の比.png", dpi=140, bbox_inches="tight")
plt.close(fig)

# ---- 音 ----
t, at = Track(60), 0.0  # 1拍 = 1秒として、秒で置く
for name, shares, late in PLANS:
    print(f"{int(at) // 60}:{int(at) % 60:02d}", name)
    for bar, (ch, share) in enumerate(zip(NAMES, shares)):
        for b in range(4):
            p = at + b * BEAT
            t.add(pluck(hz(WALK[ch][b]), 0.33), p, 0.5)
            for n in GTR[ch]:
                t.add(pluck(hz(n - 12), 0.05), p, 0.11 if b % 2 == 0 else 0.15)
            t.add(HAT, p, 0.36 if b % 2 else 0.26)
            if b % 2:
                t.add(HAT, p + share * BEAT, 0.24)
            if bar not in LONG:
                lo, hi = MOTIF[b * 2] + UP[ch], MOTIF[b * 2 + 1] + UP[ch]
                t.add(pluck(hz(lo), (share * BEAT - late) * 0.85), p + late, 0.5)
                t.add(pluck(hz(hi), (1 - share) * BEAT * 0.8), p + share * BEAT, 0.46)
        if bar in LONG:
            t.add(pluck(hz(LONG[bar]), BEAT * 2.8), at + late, 0.5)
        at += 4 * BEAT
    for n in (-24, -12, 0, 4, 9):
        t.add(pluck(hz(n), 1.2), at, 0.4 if n in (-24, 0) else 0.15)
    at += 2.2
t.save(f"{out}/ex18-3つの案の音.wav")
