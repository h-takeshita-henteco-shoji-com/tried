"""段階2-6(#209)の座学: 楽式(曲の形式)の単位と、16小節の二部形式。

ex07-楽式の単位: 動機(2小節) → 小楽節(4小節) → 大楽節(8小節) → 二部形式(16小節) の積み上がり
ex08-ちょうちょうの二部形式: 「ちょうちょう」(原曲はドイツの童謡「幼いハンス」)の旋律16小節に、a a' b a' と終止を書き込んだ楽譜(png, musicxml, mid)
ex09-ちょうちょうの音: ex08 を12平均律で。低音に、ド(主和音)とソ(属和音)の根音を鳴らす
旋律はハ長調、4分の2拍子。日本で広く歌われている版(1947年の改作)の旋律を、学習のために書き起こした
使い方: python s2_6_form.py <出力フォルダ>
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

# ---- ex07 楽式の単位 ----
fig, ax = plt.subplots(figsize=(11, 5.6))
L1, L2, L3, L4 = "#cfe3ff", "#ffe2b3", "#d9f2d0", "#f3d1e6"


def box(y, x0, n, label, color, sub=""):
    ax.add_patch(FancyBboxPatch((x0 + 0.06, y), n - 0.12, 0.75, boxstyle="round,pad=0.02", facecolor=color, edgecolor="#333"))
    ax.text(x0 + n / 2, y + (0.47 if sub else 0.37), label, ha="center", va="center", fontsize=10)
    if sub:
        ax.text(x0 + n / 2, y + 0.17, sub, ha="center", va="center", fontsize=8.5, color="#333")


rows = [
    (6.0, "動機(2小節)", [(2 * k, 2, "動機", L1, "") for k in range(8)]),
    (4.8, "小楽節(4小節)", [(0, 4, "a", L2, "半終止(ソ)"), (4, 4, "a'", L2, "ミ"),
                        (8, 4, "b", L2, "半終止(ソ)"), (12, 4, "a'", L2, "完全終止(ド)")]),
    (3.6, "大楽節(8小節)", [(0, 8, "A ＝ 前楽節 a ＋ 後楽節 a'", L3, ""), (8, 8, "B ＝ 前楽節 b ＋ 後楽節 a'", L3, "")]),
    (2.4, "二部形式(16小節)", [(0, 16, "A B(大楽節2つ)", L4, "")]),
]
for y, title, parts in rows:
    ax.text(-0.3, y + 0.37, title, ha="right", va="center", fontsize=10.5)
    for x0, n, label, col, sub in parts:
        box(y, x0, n, label, col, sub)
for k in range(16):
    ax.text(k + 0.5, 7.05, str(k + 1), ha="center", fontsize=8, color="#666")
ax.text(8, 7.45, "小節(「ちょうちょう」の場合)", ha="center", fontsize=9, color="#666")
ax.text(8, 1.75, "動機2つ ＝ 小楽節、小楽節2つ ＝ 大楽節、大楽節2つ ＝ 二部形式", ha="center", fontsize=10.5)
ax.set_xlim(-4.2, 16.3)
ax.set_ylim(1.5, 7.8)
ax.axis("off")
fig.tight_layout()
fig.savefig(f"{out}/ex07-楽式の単位.png", dpi=120)
plt.close(fig)

# ---- ex08 ちょうちょうの二部形式 ----
# (音名, 長さ(4分音符 ＝ 1)、 歌詞の目印)。1小節 ＝ 4分音符2つ
E8, Q, H = 0.5, 1.0, 2.0
A = [("G4", E8), ("E4", E8), ("E4", Q), ("F4", E8), ("D4", E8), ("D4", Q),
     ("C4", E8), ("D4", E8), ("E4", E8), ("F4", E8), ("G4", E8), ("G4", E8), ("G4", Q)]
A2 = [("G4", E8), ("E4", E8), ("E4", Q), ("F4", E8), ("D4", E8), ("D4", Q),
      ("C4", E8), ("E4", E8), ("G4", E8), ("G4", E8), ("E4", E8), ("E4", E8), ("E4", Q)]
B = [("D4", E8), ("D4", E8), ("D4", E8), ("D4", E8), ("D4", E8), ("E4", E8), ("F4", Q),
     ("E4", E8), ("E4", E8), ("E4", E8), ("E4", E8), ("E4", E8), ("F4", E8), ("G4", Q)]
A3 = A2[:9] + [("G4", E8), ("C4", H)]
SECTIONS = [("a(前楽節)", A, "半終止"), ("a'(後楽節)", A2, ""), ("b(前楽節)", B, "半終止"), ("a'(後楽節)", A3, "完全終止")]
s = stream.Stream()
s.append(meter.TimeSignature("2/4"))
for label, seq, end in SECTIONS:
    for i, (p, d) in enumerate(seq):
        x = note.Note(p, quarterLength=d)
        if i == 0:
            x.addLyric(label)
        if i == len(seq) - 1 and end:
            x.addLyric(end, lyricNumber=2)
        s.append(x)
print(export(s, f"{out}/ex08-ちょうちょうの二部形式", title="「ちょうちょう」の二部形式(ハ長調、4分の2拍子、16小節)"))


# ---- ex09 ちょうちょうの音 ----
def tone(cents, sec, amp=0.6):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (cents / 1200)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.05)


CENT = {"C4": 0, "D4": 200, "E4": 400, "F4": 500, "G4": 700}
BEAT = 0.42  # 4分音符の秒数
# 小節ごとの低音(I ＝ ド、V ＝ ソ)
BASS = ["I", "V", "I", "V", "I", "V", "I", "I", "V", "V", "I", "V", "I", "V", "I", "I"]
mel = np.concatenate([tone(CENT[p], d * BEAT) for _, seq, _ in SECTIONS for p, d in seq])
bar = 2 * BEAT
bass = np.concatenate([tone(-1200 if b == "I" else -1700, bar, 0.35) for b in BASS])
n = max(len(mel), len(bass))
y = np.zeros(n + int(RATE * 0.5))
y[:len(mel)] += mel
y[:len(bass)] += bass
w = f"{out}/ex09-ちょうちょうの音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
