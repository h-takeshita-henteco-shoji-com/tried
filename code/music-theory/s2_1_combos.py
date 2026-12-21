"""段階2-1(#204): 全音・半音の7歩の組み合わせを数える図と音。

7歩で1オクターブ(半音12個)に戻るには、全音(半音2個)5つと半音2つ(5×2+2×1=12)しかない。
半音2つを7か所のどこに置くかは 7×6÷2 = 21 通り。半音2つの離れ方で3つの組に分かれ、各組7通り(並びをずらしたもの)。
  離れ方が最大(間に全音2つと3つ): 全音階(ダイアトニック)＝教会旋法の7つ(Wikipedia「Diatonic scale」)
  間に全音1つ(反対側は4つ): 旋律的短音階(上行形)の仲間(Wikipedia「Heptatonic scale」の heptatonia secunda)
  隣り合う(間に全音0、反対側は5つ): ナポリ長音階の仲間(heptatonia tertia)

ex16-全音と半音の21通り: 3つの組の代表例と、組ごとの7通り
ex17-3つの組の音: ドを中心に、ドリア(全音階) → 旋律的短音階 → ナポリ長音階。低いドを鳴らし続ける

使い方: python s2_1_combos.py <出力フォルダ>
"""
import itertools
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

combos = []
for a, b in itertools.combinations(range(7), 2):
    st = ["全"] * 7
    st[a] = st[b] = "半"
    d = min(b - a, 7 - (b - a))
    combos.append((d, "".join(st)))
groups = {3: [], 2: [], 1: []}
for d, s in combos:
    groups[d].append(s)
TITLE = {3: "半音2つが最も離れる(間に全音2つと3つ)\n＝ 全音階。教会旋法の7つ", 2: "半音2つの間に全音1つ\n＝ 旋律的短音階(上がるときの形)の仲間",
         1: "半音2つが隣り合う\n＝ ナポリ長音階の仲間"}
fig, ax = plt.subplots(figsize=(15, 9))
for c, d in enumerate([3, 2, 1]):
    x0 = c * 5.0
    ax.text(x0, 7.9, TITLE[d], fontsize=11, va="top")
    for r, s in enumerate(sorted(groups[d])):
        y = 6.2 - r * 0.85
        for i, ch in enumerate(s):
            col = "#ffdede" if ch == "半" else "white"
            ax.add_patch(Rectangle((x0 + i * 0.55, y), 0.5, 0.6, facecolor=col, edgecolor="#333"))
            ax.text(x0 + i * 0.55 + 0.25, y + 0.3, ch, ha="center", va="center", fontsize=11, color="#d00000" if ch == "半" else "#333")
ax.text(0, -0.3, "7歩で1オクターブ(半音12個)に戻るには、全音5つと半音2つ(2×5＋1×2＝12)。半音2つの置き場所は 7×6÷2＝21通りで、離れ方で3つの組に分かれる", fontsize=11)
ax.set_xlim(-0.2, 15)
ax.set_ylim(-0.7, 8.1)
ax.axis("off")
ax.set_title("全音と半音の7歩の並べ方は21通り。教会旋法になるのは、そのうち左の7通りだけ", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex16-全音と半音の21通り.png", dpi=120)

C4 = 261.63


def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in [(1, 1), (2, 0.4), (3, 0.2)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)


SC = {"ドリア": [0, 2, 3, 5, 7, 9, 10, 12], "旋律的短音階": [0, 2, 3, 5, 7, 9, 11, 12], "ナポリ長音階": [0, 1, 3, 5, 7, 9, 11, 12]}
parts = []
for nm, ss in SC.items():
    seq = ss + ss[-2::-1]
    mel = np.concatenate([tone(C4 * 2 ** (s / 12), 0.45) for s in seq])
    parts += [mel + tone(C4 / 2, len(mel) / RATE, 0.6), np.zeros(RATE)]
w = f"{out}/ex17-3つの組の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print({d: len(v) for d, v in groups.items()})
