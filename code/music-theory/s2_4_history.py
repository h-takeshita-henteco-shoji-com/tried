"""段階2-4(#207)の座学3: 日本の音階の歴史。呂と律、律から都節への変化(陰旋化)、年表。

音の高さは12平均律(ピアノと同じ)で鳴らす。雅楽や三味線の実際の高さは、これと少しずれることがある。
呂: ド レ ミ ソ ラ(中国の雅楽の基本の音階。明治の唱歌のヨナ抜き長音階と同じ並び)
律: ド レ ファ ソ ラ(日本の雅楽で基本になった音階。小泉文夫の律音階と同じ)
都節: 律の中間音(レ と ラ)を半音1つ下げた形 ド レ♭ ファ ソ ラ♭。昔から「陰旋化」と呼ばれる変化

ex10-呂と律と都節: 3つの音階を鍵盤に。律から都節へ、どの音が下がるかを矢印で示す
ex11-呂と律と都節の音: 低いドを鳴らし続けて、呂 → 律 → 都節 の順に上がって下がる
ex12-日本の音階の年表

使い方: python s2_4_history.py <出力フォルダ>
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

C4 = 261.63
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
NAME = {0: "ド", 1: "レ♭", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 6: "ソ♭", 7: "ソ", 8: "ラ♭", 9: "ラ", 10: "シ♭", 11: "シ"}
NUC, MID, RED = "#ffb347", "#9ecbff", "#d00000"


def keyboard(ax, n_oct, hi, h=3.0):
    for i in range(7 * n_oct + 1):
        semi = (i // 7) * 12 + WHITE[i % 7]
        ax.add_patch(Rectangle((i, 0), 1, h, facecolor=hi.get(semi, "white"), edgecolor="#333", zorder=1))
        ax.text(i + 0.5, 0.25, WN[i % 7], ha="center", fontsize=11, zorder=3, clip_on=True)
    for i in range(7 * n_oct):
        if i % 7 in (0, 1, 3, 4, 5):
            semi = (i // 7) * 12 + WHITE[i % 7] + 1
            ax.add_patch(Rectangle((i + 0.7, h * 0.4), 0.6, h * 0.6, facecolor=hi.get(semi, "#222"), edgecolor="#333", zorder=2))
            if semi in hi:
                ax.text(i + 1.0, h * 0.5, NAME[semi % 12], ha="center", fontsize=9, zorder=4)


def center(semi):
    o, s = divmod(semi, 12)
    if s in WHITE:
        return o * 7 + WHITE.index(s) + 0.5
    return o * 7 + WHITE.index(s - 1) + 1.0


# ex10: 呂、律、都節。核音(ド ファ ソ ド)は橙、ほかの音は水色
RO = [0, 2, 4, 7, 9, 12]
RITSU = [0, 2, 5, 7, 9, 12]
MIYAKO = [0, 1, 5, 7, 8, 12]
ROWS = [
    ("呂  ド レ ミ ソ ラ(中国の雅楽の基本。のちの唱歌のヨナ抜き長音階と同じ並び)", RO, set()),
    ("律  ド レ ファ ソ ラ(日本の雅楽で基本になった。ミの代わりにファ)", RITSU, set()),
    ("都節  ド レ♭ ファ ソ ラ♭(律の レ と ラ を半音1つ下げる。近世の箏と三味線の音楽)", MIYAKO, {1, 8}),
]
fig, axes = plt.subplots(3, 1, figsize=(9, 8.4))
for ax, (title, sc, low) in zip(axes, ROWS):
    hi = {s: (NUC if s in (0, 5, 7, 12) and sc is not RO else MID) for s in sc}
    keyboard(ax, 1, hi)
    if low:
        for s in low:
            ax.annotate("", xy=(center(s), 3.35), xytext=(center(s + 1), 3.35),
                        arrowprops=dict(arrowstyle="->", color=RED, lw=2.2))
        ax.text(4.0, 3.75, "律から、レ と ラ が半音1つ下がる", ha="center", fontsize=11, color=RED)
    ax.set_title(title, fontsize=11.5, loc="left")
    ax.set_xlim(-0.2, 8.2)
    ax.set_ylim(-0.1, 4.2)
    ax.axis("off")
fig.text(0.5, 0.01, "橙 ＝ 核音(ド ファ ソ ド)　水色 ＝ そのほかの音　12平均律で、ドを主音にそろえた", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{out}/ex10-呂と律と都節.png", dpi=120)
plt.close(fig)


# ex11: 音
def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * k * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08)


def melody(seq):
    return np.concatenate([tone(C4 * 2 ** (s / 12), d) for s, d in seq])


def with_drone(mel, lead=1.2):
    n = len(mel) + int(RATE * (lead + 1.0))
    y = tone(C4 / 2, n / RATE, 0.3)
    i = int(RATE * lead)
    y[i:i + len(mel)] += mel
    return y


parts = []
for _, sc, _ in ROWS:
    seq = [(s, 0.45) for s in sc[:-1]] + [(12, 0.9)] + [(s, 0.45) for s in sc[-2:0:-1]] + [(0, 1.2)]
    parts += [with_drone(melody(seq)), np.zeros(RATE)]
w = f"{out}/ex11-呂と律と都節の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)

# ex12: 年表
EVENTS = [
    ("5世紀ごろ〜", "大陸の音楽が中国と朝鮮半島から伝わる。701年 雅楽寮"),
    ("9世紀半ば", "楽制改革で雅楽を日本風に整える(平安時代に律が基本になったとされる)"),
    ("14世紀", "『徒然草』199段「中国は呂の国、日本は律の国」"),
    ("1558〜1569年", "三線が琉球から堺に伝わり、三味線になる"),
    ("17世紀中ごろ", "八橋検校が、箏の調弦を律から都節に改める(平調子)"),
    ("江戸時代", "地歌、浄瑠璃、長唄。都市の音楽で都節が優勢に"),
    ("1879年", "音楽取調掛。唱歌はヨナ抜き音階(呂と同じ並び)"),
    ("1888年", "音楽取調掛『箏曲集』。さくらさくらが初めて印刷される"),
    ("1895年", "上原六四郎『俗楽旋律考』。陰旋(都節)と陽旋(田舎節)"),
    ("1920年代〜", "町田嘉章、下総皖一が各地の民謡を調べる"),
    ("1958年", "小泉文夫『日本伝統音楽の研究1』。4つのテトラコルド"),
]
fig, ax = plt.subplots(figsize=(8.4, 6.6))
n = len(EVENTS)
ax.plot([1.9, 1.9], [0.3, n - 0.3], color="#888", lw=2)
for k, (when, what) in enumerate(EVENTS):
    y = n - 1 - k + 0.5
    ax.plot(1.9, y, "o", color=RED if "都節" in what else "#1f5fbf", ms=8)
    ax.text(1.7, y, when, ha="right", va="center", fontsize=11)
    ax.text(2.1, y, what, ha="left", va="center", fontsize=11)
ax.set_xlim(0, 9.0)
ax.set_ylim(0, n)
ax.axis("off")
ax.set_title("日本の音階の年表(赤 ＝ 都節にかかわる出来事)", fontsize=12, loc="left")
fig.tight_layout()
fig.savefig(f"{out}/ex12-日本の音階の年表.png", dpi=120)
plt.close(fig)
print("ok")
