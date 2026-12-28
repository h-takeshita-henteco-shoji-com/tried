"""段階3-2(#211)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)に、8ビートのドラムを付ける。

4/4拍子。モチーフは8分音符8つで1小節。4小節(元、元、4度上に移した形、元)を2回くり返し、最後にドをのばす。
和音は、元の小節が C G7、4度上の小節が F C7(2拍ずつ。Claude が付けた)。旋律、和音、ベースは全案で同じで、ドラムだけを変える。
元の形 ドラムなし
案A 基本の8ビート: 均等なハイハットの8分音符 + バスドラム1と3 + スネア2と4
案B 跳ねるドラムに、均等な旋律: ハイハットの裏だけを 2:1 の位置へ遅らせる。旋律は均等のまま
案C 途中で土台が変わる: 前半4小節はブン・チャ(1と3が大きい)、後半4小節はバックビートの8ビート
ex17-モチーフの楽譜、ex18-3つの案のドラム(図)、ex19-3つの案の音(元の形 → 案A → 案B → 案C)。四分音符 = 126、12平均律
使い方: python s3_2_motif.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from music21 import clef, harmony, meter, note, stream

from drums import HAT, KICK, SNARE, Track, hz, pluck
from score import export

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, DARK, RED, GRAY = "#9ecbff", "#4a7fd6", "#d00000", "#cccccc"
MOTIF = [0, 7, 5, 4, 2, 5, 4, 7]
UP = [0, 0, 5, 0] * 2  # 小節ごとの移す量(半音)。3小節目と7小節目は4度上
CH = {0: [("C", 0, (0, 4, 7)), ("G7", -5, (-1, 2, 5))], 5: [("F", 5, (0, 5, 9)), ("C7", 0, (0, 4, 10))]}

# ---- 楽譜 ----
s = stream.Stream()
s.append(clef.TrebleClef())
s.append(meter.TimeSignature("4/4"))
off = 0.0
for up in UP:
    for k in range(2):
        s.insert(off + 2 * k, harmony.ChordSymbol(CH[up][k][0]))
    for j, m in enumerate(MOTIF):
        n = note.Note(quarterLength=0.5)
        n.pitch.midi = 60 + m + up
        if n.pitch.name == "A#":
            n.pitch = n.pitch.getEnharmonic()
        s.insert(off + j / 2, n)
    off += 4
s.insert(off, harmony.ChordSymbol("C"))
s.insert(off, note.Note("C4", quarterLength=4))
print([str(p).split("/")[-1] for p in export(s, f"{out}/ex17-モチーフの楽譜", title="モチーフに8ビートを付ける(旋律は全案で同じ)")])

# ---- 図 ----
SH = [b * 3 + k for b in range(4) for k in (0, 2)]
ROWS = [("案A 基本の8ビート", 8, list(range(8)), True, "ハイハットを均等に刻む。スネアが2と4"),
        ("案B 跳ねるドラム + 均等な旋律", 12, SH, True, "ハイハットの裏だけが、旋律の裏より少し遅れる"),
        ("案C 前半4小節(ブン・チャ)", 8, [], False, "低い音が大きく、2と4は軽い。刻みはない"),
        ("案C 後半4小節(8ビート)", 8, list(range(8)), True, "ここから、案Aと同じ形になる")]
fig, ax = plt.subplots(figsize=(13, 10))
for i, (name, n, hat, back, memo) in enumerate(ROWS):
    y0 = 8.4 - i * 2.7
    ax.text(0, y0 + 1.95, f"{name}　{memo}", fontsize=12)
    lanes = [("ハイハット", n, hat, BLUE, 1.0), ("バスドラム", 4, [0, 2], DARK, 1.0),
             ("スネア", 4, [1, 3], RED, 1.0 if back else 0.35)]
    for k, (lab, m, hits, c, size) in enumerate(lanes):
        y, w = y0 + 1.25 - k * 0.6, 8 / m
        ax.text(-0.15, y + 0.27, lab, ha="right", va="center", fontsize=10)
        for p in range(m):
            ax.add_patch(Rectangle((p * w, y), w, 0.55, facecolor="white", edgecolor=GRAY))
            if p in hits:
                ax.add_patch(Rectangle((p * w, y), min(w, 1) if m == 4 else w, 0.55 * size, facecolor=c))
    for b in range(5):
        ax.plot([b * 2] * 2, [y0, y0 + 1.85], color="#000", lw=2 if b in (0, 4) else 0.8)
        if b < 4:
            ax.text(b * 2 + 0.08, y0 - 0.25, str(b + 1), fontsize=10, color="#555")
ax.text(4, 11.0, "1小節のドラム。スネアの四角が低い所は、軽く叩く", ha="center", fontsize=11, color="#444")
ax.set_xlim(-1.6, 8.2)
ax.set_ylim(-0.1, 11.4)
ax.axis("off")
fig.savefig(f"{out}/ex18-3つの案のドラム.png", dpi=140, bbox_inches="tight")

# ---- 音 ----
t, at = Track(126), 0
for name in ("元の形", "案A", "案B", "案C"):
    print(round(at * t.beat, 1), "秒", name)
    for bar, up in enumerate(UP):
        for j, m in enumerate(MOTIF):
            t.add(pluck(hz(m + up), 0.22), at + j / 2, 0.5)
        for b in range(4):
            _, root, chord = CH[up][b // 2]
            t.add(pluck(hz(root - 24 if root >= 0 else root - 12), 0.4), at + b, 0.42)
            for c in chord:
                t.add(pluck(hz(c - 12), 0.2), at + b, 0.08)
        boom = name == "案C" and bar < 4
        if name != "元の形":
            for b in range(4):
                if b % 2 == 0:
                    t.add(KICK, at + b, 0.85)
                else:
                    t.add(SNARE, at + b, 0.13 if boom else 0.6)
                if not boom:
                    t.add(HAT, at + b, 0.3)
                    t.add(HAT, at + b + (2 / 3 if name == "案B" else 0.5), 0.24)
        at += 4
    t.add(pluck(hz(0), 1.6), at, 0.5)
    t.add(pluck(hz(-24), 1.6), at, 0.45)
    if name != "元の形":
        t.add(KICK, at, 0.85)
    at += 5
t.save(f"{out}/ex19-3つの案の音.wav")
