"""段階3-1(#210)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、シンコペーションで書き換える。

2/4拍子。モチーフを2回くり返して4小節にし、最後にドを1小節のばす。左手はラグタイムの刻み(低音と和音を8分で交互に)。
和音は C | G7 | C | G7 | C(Claude が付けた)。
元の形 8分音符を均等に(シンコペーションなし)
案A 拍ごとに 16分・8分・16分 → 8分。ラグタイムの右手の形(座学の手順4)。長い音が8分の裏をまたぐ
案B 先取り。小節の頭に来る音(レ、ド)を16分早く始め、小節線をまたいでのばす(座学の手順5)
案C 3+3+2。1小節を 3+3+1+1 の16分に分け、最初の2音を長く強く(座学の 3+3+2)。2つ目の音が2拍目の頭をまたぐ
ex12-3つの案の楽譜(png, musicxml, mid)、ex14-3つの案の升目(各案の2小節目を16分の升目に描き、拍の頭をまたぐ音を赤に)、ex13-3つの案の音(元の形 → 案A → 案B → 案C)。12平均律、四分音符 = 80
使い方: python s3_1_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import meter, note, stream, tie

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
MOTIF = [0, 7, 5, 4, 2, 5, 4, 7]  # ドからの半音の数
NAMES = {0: "C4", 2: "D4", 4: "E4", 5: "F4", 7: "G4"}

# 各案は、4小節(16分 32個)の中の (始まり, 長さ) を16個。単位は16分音符
PLAIN = [(p * 2, 2) for p in range(16)]
# 案A は、1小節の4音を 1拍目に3音(16・8・16)、2拍目に1音(4分)で割り振る
A = []
for bar in range(4):
    A += [(bar * 8 + 0, 1), (bar * 8 + 1, 2), (bar * 8 + 3, 1), (bar * 8 + 4, 4)]
B = []
for bar in range(4):
    t0 = bar * 8
    if bar == 0:
        B += [(0, 2), (2, 2), (4, 2), (6, 1)]
    else:
        B += [(t0 - 1, 3), (t0 + 2, 2), (t0 + 4, 2), (t0 + 6, 1)]
C = []
for bar in range(4):
    C += [(bar * 8 + 0, 3), (bar * 8 + 3, 3), (bar * 8 + 6, 1), (bar * 8 + 7, 1)]
PLANS = [("元の形", PLAIN), ("案A 16分・8分・16分", A), ("案B 先取り", B), ("案C 3+3+2", C)]
END = 32  # 最後のドの始まり(5小節目の頭)。案B だけは16分早く始めて先取りする
CHORDS = ["C", "G7", "C", "G7", "C"]


def pitches():
    return [MOTIF[i % 8] for i in range(16)]


# ---- 楽譜(右手だけ) ----
s = stream.Stream()
s.append(meter.TimeSignature("2/4"))
for name, pat in PLANS:
    seq = pat + [(END - 1, 9) if name.startswith("案B") else (END, 8)]
    ps = pitches() + [0]
    cur = 0
    for k, ((st, ln), p) in enumerate(zip(seq, ps)):
        if st > cur:
            s.append(note.Rest(quarterLength=(st - cur) / 4))
        # 拍の途中で始まり、次の拍の頭をまたぐ音は、拍の頭で分けてタイでつなぐ(段階0-2 で学んだ書き方)
        parts, a = [], st
        while a < st + ln:
            b = min(st + ln, (a // 4 + 1) * 4) if a % 4 else st + ln
            parts.append(b - a)
            a = b
        for j, q in enumerate(parts):
            n = note.Note(NAMES[p], quarterLength=q / 4)
            if len(parts) > 1:
                n.tie = tie.Tie("start" if j == 0 else "stop" if j == len(parts) - 1 else "continue")
            if k == 0 and j == 0:
                n.addLyric(name)
            s.append(n)
        cur = st + ln
    end_bar = 40
    if cur < end_bar:
        s.append(note.Rest(quarterLength=(end_bar - cur) / 4))
s = s.makeNotation()  # 小節線と拍の頭をまたぐ音を分けて、タイでつなぐ
print(export(s, f"{out}/ex12-3つの案の楽譜", title="モチーフをシンコペーションで(元の形、案A 16分・8分・16分、案B 先取り、案C 3+3+2)"))

# ---- 升目の図(楽譜を読めなくても、どの音が拍の頭をまたぐか見えるように) ----
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
JP = {0: "ド", 2: "レ", 4: "ミ", 5: "ファ", 7: "ソ"}
fig, ax = plt.subplots(figsize=(11, 6))
for i, (name, pat) in enumerate(PLANS):
    y = 4.5 - i * 1.4
    for p in range(10):
        ax.add_patch(Rectangle((p, y), 1, 0.5, facecolor="white" if p < 8 else "#f4f4f4", edgecolor="#cccccc"))
    for b in (0, 8):
        ax.plot([b, b], [y - 0.1, y + 0.6], color="#000", lw=2)
    ax.plot([4, 4], [y - 0.05, y + 0.55], color="#666", lw=1, ls="--")
    for (st, ln), pc in zip(pat, pitches()):
        a, e = st - 8, st - 8 + ln  # 2小節目(16分の8から15)を描く。次の小節へのびる分は灰色の升目に
        if e <= 0 or a >= 10:
            continue
        a, e = max(a, 0), min(e, 10)
        cross = any(q % 4 == 0 for q in range(st + 1, st + ln))
        ax.add_patch(Rectangle((a + 0.05, y + 0.08), e - a - 0.1, 0.34, facecolor="#d00000" if cross else "#4a7fd6"))
        ax.text((a + e) / 2, y + 0.25, JP[pc], ha="center", va="center", fontsize=9, color="white")
    ax.text(-0.3, y + 0.25, name, ha="right", va="center", fontsize=11)
for p, c in enumerate(["1", "", "と", "", "2", "", "と", ""]):
    ax.text(p + 0.5, 5.5, c, ha="center", fontsize=10, color="#666")
ax.text(9, 5.5, "次の小節", ha="center", fontsize=9, color="#666")
ax.text(4.5, -0.2, "各案の2小節目(レ ファ ミ ソ)。赤 = 拍の頭をまたいでのびる音", ha="center", fontsize=10)
ax.set_xlim(-4.5, 10.3)
ax.set_ylim(-0.5, 5.9)
ax.axis("off")
fig.savefig(f"{out}/ex14-3つの案の升目.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---- 音 ----
S = 60 / 80 / 4


def pluck(f, sec, amp):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.45), (3, 0.25), (4, 0.12)])
    return amp * y * np.exp(-t * 2.5) * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.03)


def hz(semi):
    return 261.63 * 2 ** (semi / 12)


LH = {"C": (-24, [-8, -5, 0]), "G7": (-29, [-7, -1, 2])}
ev, t = [], 0.0
for name, pat in PLANS:
    for bar, ch in enumerate(CHORDS):
        bass, chord = LH[ch]
        for s16, kind in ((0, "b"), (2, "c"), (4, "b2"), (6, "c")):
            st = t + (bar * 8 + s16) * S
            if bar == 4 and s16 > 0:
                break
            if kind == "c":
                ev += [(st, hz(c), 2 * S * 0.8, 0.18) for c in chord]
            else:
                ev.append((st, hz(bass + (7 if kind == "b2" else 0)), (8 if bar == 4 else 2) * S * 0.9, 0.38))
    seq = pat + [(END - 1, 9) if name.startswith("案B") else (END, 8)]
    for (st, ln), p in zip(seq, pitches() + [0]):
        strong = st % 4 == 0 or ln >= 3 or st % 2 == 1 and ln >= 2
        ev.append((t + st * S, hz(p + 12), ln * S * 0.95, 0.55 if strong else 0.35))
    t += 40 * S + 1.0
y = np.zeros(int(RATE * (t + 1)))
for st, f, d, a in ev:
    x = pluck(f, d, a)
    i = int(RATE * st)
    y[i:i + len(x)] += x
w = f"{out}/ex13-3つの案の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
