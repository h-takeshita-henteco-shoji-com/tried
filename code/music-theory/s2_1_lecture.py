"""段階2-1(#204)の座学の図と音。

ex05-正格と変格: 第1旋法(正格ドリア)と第2旋法(変格ヒポドリア)。同じ終止音レで、音域(アンビトゥス)と朗唱音が違う
  第1旋法: 音域 レ〜上のレ、朗唱音 ラ(終止音の5度上)。第2旋法: 音域 下のラ〜ラ、朗唱音 ファ(終止音の3度上)
  (Wikipedia「Mode (music)」「Gregorian chant」英語版)
ex06-第1旋法と第2旋法の音: 終止音レを低く鳴らし続け、第1旋法の音域を上がって下がる → 第2旋法の音域を上がって下がる。
  最後に、それぞれの朗唱音を長く鳴らす
ex07-ドリアとエオリアの違い: レから始める同じメロディーを、エオリア(シ♭)→ドリア(シ)で。違うのは6番目の音だけ
ex08-旋法の歴史: 年表

使い方: python s2_1_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

# --- ex05 正格と変格(白鍵を A3 から A5 まで並べる)
WH = ["ラ", "シ", "ド", "レ", "ミ", "ファ", "ソ"]  # A3 から
keys = [WH[i % 7] for i in range(16)]  # A3..A5
fig, ax = plt.subplots(figsize=(14, 5.5))
for i, k in enumerate(keys):
    ax.add_patch(Rectangle((i, 0), 0.95, 1.2, facecolor="white", edgecolor="#333"))
    ax.text(i + 0.47, 0.25, k, ha="center", fontsize=11)
fin = [3, 10]  # レ4 の位置は 3(A3=0, B3=1, C4=2, D4=3)
for i in (3,):
    ax.add_patch(Rectangle((i, 0), 0.95, 1.2, facecolor="#ffe4b5", edgecolor="#333"))
    ax.text(i + 0.47, 0.25, "レ", ha="center", fontsize=11)
    ax.text(i + 0.47, 0.7, "終止音", ha="center", fontsize=9, color="#b05a00")


def band(y, a, b, col, label, tenor, tname):
    ax.add_patch(Rectangle((a, y), b - a + 0.95, 0.35, facecolor=col, alpha=0.35, edgecolor=col))
    ax.text(a - 0.2, y + 0.17, label, ha="right", va="center", fontsize=11, color=col)
    ax.plot([tenor + 0.47], [y + 0.17], marker="o", ms=11, color=col)
    ax.text(tenor + 0.47, y + 0.5, f"朗唱音 {tname}", ha="center", fontsize=10, color=col)


band(1.6, 3, 10, "#1f5fbf", "第1旋法(正格)\n音域 レ〜上のレ", 7, "ラ")
band(2.6, 0, 7, "#2a8a3a", "第2旋法(変格)\n音域 下のラ〜ラ", 5, "ファ")
ax.set_xlim(-4.2, 16.2)
ax.set_ylim(-0.2, 3.5)
ax.axis("off")
ax.set_title("同じ終止音レでも、音域と朗唱音(何度もくり返して唱える音)で2つの旋法に分ける。正格は終止音から上へ、変格は終止音をはさむ", loc="left", fontsize=12)
fig.tight_layout()
fig.savefig(f"{out}/ex05-正格と変格.png", dpi=120)

# --- 音
A3 = 220.0
WSEMI = [0, 2, 3, 5, 7, 8, 10]  # A B C D E F G(A からの半音)
semi = lambda i: WSEMI[i % 7] + 12 * (i // 7)
f = lambda s: A3 * 2 ** (s / 12)


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


def run(idx, tenor):
    seq = list(range(idx[0], idx[1] + 1))
    seq = seq + seq[-2::-1]
    mel = np.concatenate([tone(f(semi(i)), 0.4) for i in seq] + [tone(f(semi(tenor)), 1.6)])
    return mel + tone(f(semi(3) - 12), len(mel) / RATE, 0.5)


y = np.concatenate([run((3, 10), 7), np.zeros(RATE), run((0, 7), 5), np.zeros(RATE // 2)])
w = f"{out}/ex06-第1旋法と第2旋法の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# ex07: レから。度数 1 2 3 4 5 6 5 4 3 2 1 を、6番目だけ変えて
D4 = 293.66
deg = [0, 1, 2, 3, 4, 5, 4, 3, 2, 3, 1, 0]
AEO = [0, 2, 3, 5, 7, 8, 10, 12]
DOR = [0, 2, 3, 5, 7, 9, 10, 12]
def phrase(sc):
    mel = np.concatenate([tone(D4 * 2 ** (sc[d] / 12), 0.42) for d in deg] + [tone(D4, 1.0)])
    return mel + tone(D4 / 2, len(mel) / RATE, 0.5)
y = np.concatenate([phrase(AEO), np.zeros(RATE), phrase(DOR), np.zeros(RATE // 2)])
w = f"{out}/ex07-ドリアとエオリアの違い.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# --- ex08 年表
EV = [(750, "750年ごろ グレゴリオ聖歌が形になり始める(9〜10世紀とする説もある)", 0),
      (797, "795〜800年ごろ 8つの旋法で聖歌を分類した\n最古の本(サン・リキエのトナリウス)", 1),
      (930, "930年ごろ 聖歌を書いた最古の楽譜(ネウマ)", 0),
      (1025, "1025年ごろ グイド・ダレッツォ『ミクロログス』\n譜線とドレミ(ウト・レ・ミ)。歌い手の修業10年→1〜2年", 1),
      (1200, "12世紀末〜1600年ごろ ムジカ・フィクタ\n(書かれていない半音の上げ下げ)", 0),
      (1547, "1547年 グラレアヌス『ドデカコルドン』\nイオニアとエオリアを足して12の旋法に", 1),
      (1600, "1600年ごろ 旋法から長調・短調(調性)へ", 0),
      (1840, "1840年 フェティスが「調性」の語を広める", 1),
      (1903, "1903年 ソレム修道院の聖歌の復元を\nローマ教皇が認める", 0),
      (1953, "1953年 ジョージ・ラッセル\n『リディアン・クロマティック・コンセプト』", 1),
      (1958, "1958年 マイルス「Milestones」\n最初のモードの曲", 0),
      (1959, "1959年『Kind of Blue』「So What」", 1)]
fig, ax = plt.subplots(figsize=(12, 9))
n = len(EV)
ax.plot([0, 0], [0.3, n - 0.3], color="#333", lw=1.5)
for i, (yr, txt, side) in enumerate(EV):
    y = n - 1 - i + 0.5
    ax.plot([0], [y], "o", color="#1f5fbf", ms=8)
    ax.text(0.25, y, txt.replace("\n", " "), va="center", fontsize=11)
ax.set_xlim(-0.5, 10)
ax.set_ylim(0, n)
ax.axis("off")
ax.set_title("旋法の歴史(上から古い順)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex08-旋法の歴史.png", dpi=120)
print("ok")
