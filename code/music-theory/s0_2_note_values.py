"""段階0-2(#191): 音符の長さを、楽譜・長さの図・音で並べる。

ex01: 4分の4拍子の1小節を、全音符から16分音符まで、半分ずつ分けた楽譜。最後の段は3連符(1拍を3つに分ける)
ex02: 同じ並びを、1拍の長さを1とした横棒で描いた図。楽譜を読めなくても、長さの比が見える
ex01.wav: 各段を順に鳴らす。下で拍を刻む低い音を鳴らし続けるので、1拍に何個の音が入るかを聴き比べられる
"""
import sys

import matplotlib.pyplot as plt
from matplotlib import font_manager
from music21 import clef, meter, note, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# (名前, 1つの音符の長さ[拍], 1小節に入る数)
ROWS = [
    ("全音符", 4, 1),
    ("2分音符", 2, 2),
    ("4分音符", 1, 4),
    ("8分音符", 1 / 2, 8),
    ("16分音符", 1 / 4, 16),
    ("3連符(8分)", 1 / 3, 12),
]

# --- ex01: 楽譜。段を縦にそろえ、同じ1小節の中の分け方を比べる
sc = stream.Score()
for name, ql, n in ROWS:
    p = stream.Part()
    p.partName = name
    p.append(clef.TrebleClef())
    p.append(meter.TimeSignature("4/4"))
    for _ in range(n):
        p.append(note.Note("C5", quarterLength=ql))
    sc.insert(0, p)
print(export(sc, f"{out}/ex01-音符の長さ", title="1小節(4拍)を半分ずつ分ける"))

# --- ex02: 長さの図
for f in font_manager.findSystemFonts():
    if "Hiragino" in f or "ヒラギノ" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = ["Hiragino Sans", "Hiragino Maru Gothic Pro", "sans-serif"]
fig, ax = plt.subplots(figsize=(11, 4.8))
colors = ["#2a6fdb", "#2a6fdb", "#2a6fdb", "#2a6fdb", "#2a6fdb", "#e07a1f"]
for i, ((name, ql, n), c) in enumerate(zip(ROWS, colors)):
    y = len(ROWS) - 1 - i
    for k in range(n):
        ax.add_patch(plt.Rectangle((k * ql + 0.03, y + 0.15), ql - 0.06, 0.7, color=c, alpha=0.85))
    label = f"{name}  1つ={ql:g}拍" if ql >= 1 or ql in (0.5, 0.25) else f"{name}  1つ=3分の1拍"
    ax.text(-0.1, y + 0.5, label, ha="right", va="center", fontsize=12)
for b in range(5):
    ax.axvline(b, color="gray", lw=1 if b in (0, 4) else 0.6, ls="-" if b in (0, 4) else "--")
ax.set_xlim(0, 4)
ax.set_ylim(0, len(ROWS))
ax.set_xticks([0.5, 1.5, 2.5, 3.5], ["1拍目", "2拍目", "3拍目", "4拍目"], fontsize=11)
ax.set_yticks([])
for s in ("left", "right", "top"):
    ax.spines[s].set_visible(False)
ax.set_title("1小節(4拍)の中の、音符1つの長さ。青は半分ずつ、橙は1拍を3つに分ける", fontsize=13, pad=12)
fig.subplots_adjust(left=0.27, right=0.98, top=0.88, bottom=0.1)
fig.savefig(f"{out}/ex02-音符の長さを棒で見る.png", dpi=150)
print(f"{out}/ex02-音符の長さを棒で見る.png")

# --- ex01.wav: 各段を1小節ずつ。拍を刻む低い音(ド C3)を下で鳴らし続ける
BEAT = 0.75  # 1拍の秒数(1分に80拍)
C5, C3 = note.Note("C5").pitch.frequency, note.Note("C3").pitch.frequency
events, t = [], 0.0
for name, ql, n in ROWS:
    events += [(t + b * BEAT, C3, 0.12, 0.5) for b in range(4)]
    events += [(t + k * ql * BEAT, C5, ql * BEAT * 0.92, 1.0) for k in range(n)]
    t += 6 * BEAT  # 1小節(4拍)のあとに2拍休む
print(write_events(f"{out}/ex01-音符の長さ.wav", events))
