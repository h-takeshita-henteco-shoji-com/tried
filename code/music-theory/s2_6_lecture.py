"""段階2-6(#209)の座学: 音律と音階を組み合わせ、モチーフから16小節の小品を組み立てる。

ex01-音律と音階の2段: 音律 ＝ 高さの候補(灰色の目盛り)、音階 ＝ その中から選んだ音(青い点)。4つの組み合わせ
  12平均律 × ドリア旋法(#204)、5度を積んだ高さ × メジャー・ペンタトニック(#200, #208)、
  53分割 × ヒジャーズのジンス(#206)、スレンドロ × スレンドロの5音(#203。5等分の型)
ex02-純正律で旋律をずらす: 純正律のハ長調で、5度と短3度の幅を並べる。レ–ラ だけ 680セント、レ–ファ だけ 294セント
ex03-純正律の5度の音: 純正律のハ長調の ド–ソ(702)→ レ–ラ(680)→ 12平均律の レ–ラ(700)。2音を同時に鳴らす
ex04-16小節の形: 8小節の文(センテンス)と楽節(ピリオド)、それを2倍にした16小節の形
ex05-モチーフの展開: 原形、反復進行、分割、音程の変更、リズムのずらし(楽譜 png, musicxml, mid)
ex06-モチーフの展開の音: ex05 を12平均律で順に鳴らす

セント ＝ 半音を100に分けた単位。純正な比 a:b は 1200×log2(b/a) セント
使い方: python s2_6_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
from music21 import meter, note, stream

from score import export
from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
BLUE, GRAY, RED = "#4a7fd6", "#bbbbbb", "#d00000"


def c(ratio):
    return 1200 * np.log2(ratio)


# ---- ex01 音律と音階の2段 ----
pyth = sorted(c(3 ** k / 2 ** int(np.floor(np.log2(3 ** k)))) for k in range(12))  # 5度を11回積んだ12音
ROWS = [
    ("12平均律 × ドリア旋法(So What)", [100 * k for k in range(12)],
     [(0, "ド"), (200, "レ"), (300, "ミ♭"), (500, "ファ"), (700, "ソ"), (900, "ラ"), (1000, "シ♭")]),
    ("5度を積んだ高さ(ピタゴラス音律) × メジャー・ペンタトニック", pyth,
     [(0, "ド"), (c(9 / 8), "レ"), (c(81 / 64), "ミ"), (c(3 / 2), "ソ"), (c(27 / 16), "ラ")]),
    ("53分割 × ヒジャーズのジンス(トルコの理論)", [1200 * k / 53 for k in range(53)],
     [(0, "ド"), (1200 * 5 / 53, "レ♭"), (1200 * 17 / 53, "ミ"), (1200 * 22 / 53, "ファ"), (1200 * 31 / 53, "ソ")]),
    ("スレンドロ(5等分の型) × スレンドロの5音", [240 * k for k in range(5)],
     [(240 * k, n) for k, n in enumerate(["1", "2", "3", "5", "6"])]),
]
fig, axes = plt.subplots(len(ROWS), 1, figsize=(10, 7.2))
for ax, (title, grid, pick) in zip(axes, ROWS):
    ax.axhline(0, color="#666", lw=1, zorder=0)
    for g in grid:
        ax.plot([g, g], [-0.25, 0.25], color=GRAY, lw=1.2, zorder=1)
    for x, name in pick:
        ax.plot(x, 0, "o", color=BLUE, ms=11, zorder=3)
        ax.text(x, 0.45, name, ha="center", fontsize=11)
        ax.text(x, -0.75, f"{x:.0f}", ha="center", fontsize=8, color="#555")
    ax.set_title(title, loc="left", fontsize=11)
    ax.set_xlim(-30, 1230)
    ax.set_ylim(-1.0, 0.9)
    ax.axis("off")
fig.text(0.5, 0.01, "灰色の目盛り ＝ 音律が決めた高さの候補。青い点 ＝ 音階が選んだ音。数字はドからのセント(1200 ＝ 1オクターブ)",
         ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex01-音律と音階の2段.png", dpi=120)
plt.close(fig)

# ---- ex02 純正律で旋律をずらす ----
JUST = [(0, "ド", 1), (c(9 / 8), "レ", 9 / 8), (c(5 / 4), "ミ", 5 / 4), (c(4 / 3), "ファ", 4 / 3),
        (c(3 / 2), "ソ", 3 / 2), (c(5 / 3), "ラ", 5 / 3), (c(15 / 8), "シ", 15 / 8), (1200, "ド", 2)]
fig, axes = plt.subplots(2, 1, figsize=(10, 5.6))
for ax, (title, pairs) in zip(axes, [
    ("5度(4つ上の音)。ふつうは 3:2 ＝ 702セント", [(0, 4), (1, 5), (2, 6), (3, 7)]),
    ("短3度(2つ上の音)。ふつうは 6:5 ＝ 316セント", [(1, 3), (2, 4), (5, 7)]),
]):
    for x, name, _ in JUST:
        ax.plot(x, 0, "s", color="#333", ms=8)
        ax.text(x, -0.5, name, ha="center", fontsize=11)
    for row, (a, b) in enumerate(pairs):
        xa, xb = JUST[a][0], JUST[b][0]
        w = xb - xa
        bad = abs(w - (702 if b - a == 4 else 316)) > 5
        y = 0.6 + row * 0.55
        ax.annotate("", xy=(xb, y), xytext=(xa, y),
                    arrowprops=dict(arrowstyle="->", color=RED if bad else BLUE, lw=2))
        ax.text((xa + xb) / 2, y + 0.12, f"{JUST[a][1]}–{JUST[b][1]} {w:.0f}", ha="center", fontsize=10,
                color=RED if bad else "#333")
    ax.set_title(title, loc="left", fontsize=11)
    ax.set_xlim(-60, 1260)
    ax.set_ylim(-0.9, 0.6 + len(pairs) * 0.55 + 0.2)
    ax.axis("off")
fig.text(0.5, 0.01, "純正律のハ長調(ド 1/1、レ 9/8、ミ 5/4、ファ 4/3、ソ 3/2、ラ 5/3、シ 15/8)。赤 ＝ ほかより 22セント(シントニック・コンマ)狭い",
         ha="center", fontsize=9.5)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(f"{out}/ex02-純正律で旋律をずらす.png", dpi=120)
plt.close(fig)


# ---- ex03 純正律の5度の音 ----
def tone(cs, sec, amp=0.5):
    t = np.arange(int(RATE * sec)) / RATE
    y = 0
    for x in cs:
        f = C4 * 2 ** (x / 1200)
        y = y + sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.35), (4, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.2)


gap = np.zeros(int(RATE * 0.5))
y = np.concatenate([tone([0, c(3 / 2)], 2.5), gap, tone([c(9 / 8), c(5 / 3)], 2.5), gap, tone([200, 900], 2.5)])
w = f"{out}/ex03-純正律の5度の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# ---- ex04 16小節の形 ----
fig, ax = plt.subplots(figsize=(11, 6.2))


def bar(y, x0, n, label, color, sub=""):
    ax.add_patch(FancyBboxPatch((x0 + 0.05, y), n - 0.1, 0.7, boxstyle="round,pad=0.02", facecolor=color, edgecolor="#333"))
    ax.text(x0 + n / 2, y + 0.42, label, ha="center", va="center", fontsize=10)
    if sub:
        ax.text(x0 + n / 2, y + 0.15, sub, ha="center", va="center", fontsize=8, color="#333")


L1, L2, L3 = "#cfe3ff", "#ffe2b3", "#d9f2d0"
rows = [
    (7.2, "8小節の文(センテンス)", [(0, 2, "基本の形", L1, ""), (2, 2, "くり返す", L1, ""),
                              (4, 4, "続き: 分けて急ぎ、終止へ", L2, "終止")]),
    (6.0, "8小節の楽節(ピリオド)", [(0, 2, "基本の形", L1, ""), (2, 2, "対照の形", L3, "弱い終止"),
                              (4, 2, "基本の形", L1, ""), (6, 2, "対照(変える)", L3, "強い終止")]),
    (4.4, "16小節の楽節(楽節2つ分)", [(0, 8, "前半 ＝ 8小節の文", L1, "弱い終止"), (8, 8, "後半 ＝ 同じ始まりの8小節の文", L1, "強い終止")]),
    (3.2, "16小節の文(文を2倍に)", [(0, 4, "基本の形(4小節)", L1, ""), (4, 4, "くり返す", L1, ""),
                              (8, 8, "続き: 細かく分け、急ぎ、終止へ", L2, "強い終止")]),
]
for y, title, parts in rows:
    ax.text(-0.3, y + 0.35, title, ha="right", va="center", fontsize=10)
    for x0, n, label, col, sub in parts:
        bar(y, x0, n, label, col, sub)
for k in range(17):
    ax.text(k + 0.5, 8.15, str(k + 1) if k < 16 else "", ha="center", fontsize=8, color="#666")
ax.text(8, 8.55, "小節", ha="center", fontsize=9, color="#666")
ax.text(8, 2.3, "弱い終止 ＝ 主音以外(多くは5度の和音)で区切る。強い終止 ＝ 主音で閉じる", ha="center", fontsize=10)
ax.set_xlim(-5.2, 16.3)
ax.set_ylim(2.0, 8.9)
ax.axis("off")
fig.tight_layout()
fig.savefig(f"{out}/ex04-16小節の形.png", dpi=120)
plt.close(fig)

# ---- ex05 モチーフの展開 ----
MOTIF = [("C4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("D4", 1), ("F4", 1), ("E4", 1), ("G4", 1)]
VARS = [
    ("原形", MOTIF),
    ("反復進行(全体を1音上へ)", [("D4", 1), ("A4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("G4", 1), ("F4", 1), ("A4", 1)]),
    ("分割(後ろ4音だけをくり返す)", [("D4", 1), ("F4", 1), ("E4", 1), ("G4", 1)] * 2),
    ("音程の変更(リズムはそのまま)", [("C4", 1), ("C5", 1), ("B4", 1), ("A4", 1), ("G4", 1), ("A4", 1), ("B4", 1), ("C5", 1)]),
    ("リズムのずらし(半拍遅らせる)", [("rest", 0.5)] + MOTIF[:-1] + [("G4", 0.5)]),
]
s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for label, seq in VARS:
    for i, (p, d) in enumerate(seq):
        x = note.Rest(quarterLength=d) if p == "rest" else note.Note(p, quarterLength=d)
        if i == 0:
            x.addLyric(label)
        s.append(x)
print(export(s, f"{out}/ex05-モチーフの展開", title="モチーフの展開(主音ド。1つの技法に2小節)"))

# ---- ex06 モチーフの展開の音 ----
NOTE_C = {"C4": 0, "D4": 200, "E4": 400, "F4": 500, "G4": 700, "A4": 900, "B4": 1100, "C5": 1200}
BEAT = 0.42
parts = []
for label, seq in VARS:
    mel = []
    for p, d in seq:
        sec = d * BEAT
        mel.append(np.zeros(int(RATE * sec)) if p == "rest" else tone([NOTE_C[p]], sec, 0.6))
    mel = np.concatenate(mel)
    drone = tone([-1200], len(mel) / RATE + 0.6, 0.25)
    drone[:len(mel)] += mel
    parts += [drone, np.zeros(int(RATE * 0.5))]
w = f"{out}/ex06-モチーフの展開の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
