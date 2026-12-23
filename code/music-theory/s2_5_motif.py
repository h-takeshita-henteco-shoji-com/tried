"""段階2-5(#208)の作曲課題: 共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、ブルース・スケールで書く。

ドのブルース・スケールは ド ミ♭ ファ ソ♭ ソ シ♭。モチーフの ド ソ ファ は、そのまま残る。
ミ と レ はブルース・スケールにないので、置き換え方を案にする。
案A ミをミ♭に、レをドにする(鍵盤の音だけ。12平均律)
案B 案Aのミ♭を、ギターのチョーキングのように、350セントまで上げる(鍵盤のあいだの高さ)
案C 案Bのあと、ブルース・スケールを ソ♭ ファ ミ♭ ド と下がって終わる(ソ♭ ＝ 下げた5度)
低いドを鳴らし続ける。

ex07-3つの案の楽譜(png, musicxml, mid)。楽譜は滑らせる動きを書けないので、歌詞に「↗」を付ける
ex08-3つの案の音(案A → 案B → 案C)
ex09-3つの案の高さ: 横を時間、縦をセントにして、案Bと案Cでミ♭が上がる様子を見せる
使い方: python s2_5_motif.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from music21 import meter, note, pitch, stream

from score import export
from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
BEND = 350  # 滑らせた先の高さ(セント)。座学の「下げた3度として報告される幅」の上の端

SPELL = {0: "C4", 300: "E-4", 500: "F4", 600: "G-4", 700: "G4"}
JA = {0: "ド", 300: "ミ♭", 500: "ファ", 600: "ソ♭", 700: "ソ"}


def plan(name):
    """(高さのセント, 拍, 滑らせるか) の並び。"""
    b = name != "A"
    seq = [(0, 1, False), (700, 1, False), (500, 1, False), (300, 1, b),
           (0, 1, False), (500, 1, False), (300, 1, b), (700, 2, False)]
    if name == "C":
        seq = seq[:-1] + [(700, 1, False), (600, 1, False), (500, 1, False), (300, 1, False), (0, 2, False)]
    return seq


# 楽譜
s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for p in "ABC":
    notes = plan(p)
    for i, (c, d, bend) in enumerate(notes):
        x = note.Note(pitch.Pitch(SPELL[c]), quarterLength=d)
        x.addLyric(JA[c] + ("↗" if bend else ""))
        if i == 0:
            x.addLyric(f"案{p}")
        s.append(x)
    rest = (4 - sum(d for _, d, _ in notes) % 4) % 4
    if rest:
        s.append(note.Rest(quarterLength=rest))
print(export(s, f"{out}/ex07-3つの案の楽譜", title="モチーフをブルース・スケールで書く(主音ド。↗ ＝ 350セントまで滑らせる)"))


# 音
def tone(c0, c1, sec, amp=1.0):
    n = int(RATE * sec)
    t = np.arange(n) / RATE
    c = c0 + (c1 - c0) * np.clip((t - 0.08) / max(sec * 0.6, 0.1), 0, 1)
    ph = 2 * np.pi * np.cumsum(C4 * 2 ** (c / 1200)) / RATE
    y = sum(a * np.sin(k * ph) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08)


BEAT = 0.5
parts, curves, t0 = [], {}, 0.0
for p in "ABC":
    mel, xs, ys = [], [], []
    for c, d, bend in plan(p):
        sec = d * BEAT
        mel.append(tone(c, BEND if bend else c, sec))
        tt = np.linspace(0, sec, 50)
        xs += list(tt + sum(len(m) for m in mel[:-1]) / RATE)
        ys += list(c + ((BEND - c) * np.clip((tt - 0.08) / (sec * 0.6), 0, 1) if bend else 0 * tt))
    mel = np.concatenate(mel)
    lead = 0.8
    y = tone(-1200, -1200, len(mel) / RATE + lead + 0.8, 0.3)
    y[int(RATE * lead):int(RATE * lead) + len(mel)] += mel
    parts += [y, np.zeros(int(RATE * 0.6))]
    curves[p] = (xs, ys)
w = f"{out}/ex08-3つの案の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# 高さの図
fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
for ax, p in zip(axes, "ABC"):
    xs, ys = curves[p]
    for c in (0, 300, 400, 500, 600, 700):
        ax.axhline(c, color="#ddd" if c == 400 else "#bbb", lw=1, ls=":" if c == 400 else "-", zorder=0)
        ax.text(-0.15, c, (JA.get(c) or "ミ") + f" {c}", ha="right", va="center", fontsize=9,
                color="#aaa" if c == 400 else "#333")
    ax.plot(xs, ys, color="#4a7fd6", lw=3)
    ax.axhspan(300, BEND, color="#4a7fd6", alpha=0.08)
    ax.set_title({"A": "案A ミ→ミ♭、レ→ド(鍵盤の音だけ)", "B": "案B ミ♭を350セントまで滑らせる",
                  "C": "案C 案Bのあと、ソ♭ ファ ミ♭ ド と下がる"}[p], fontsize=11, loc="left")
    ax.set_ylim(-60, 760)
    ax.set_yticks([])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
axes[-1].set_xlabel("秒")
fig.text(0.5, 0.01, "縦 ＝ ドからのセント(100セント ＝ 半音1つ)。点線のミ(400)は、ブルース・スケールにない", ha="center", fontsize=10)
fig.tight_layout(rect=(0.06, 0.03, 1, 1))
fig.savefig(f"{out}/ex09-3つの案の高さ.png", dpi=120)
plt.close(fig)
print("ok")
