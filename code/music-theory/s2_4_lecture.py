"""段階2-4(#207)の座学: 日本の4つの音階を、小泉文夫のテトラコルド(核音の枠)で見る。

音の高さは12平均律(ピアノと同じ)で鳴らす。実際の歌や三味線の高さは、これと少しずれることがある。
核音: 完全4度(半音5つ)離れた2つの音。旋律の中で動かない、骨組みの音
中間音: 2つの核音のあいだに入る1つの音。どこに入るかで、4種類のテトラコルドに分かれる

ex01-4つのテトラコルド: ドとファを核音にして、中間音を レ♭ / レ / ミ♭ / ミ に置いた4つ
ex02-4つの音階: 同じ種類のテトラコルドを、ド〜ファ と ソ〜ド に2つ並べた4つの音階(全音で離して並べる)
ex03-4つの音階の音: 低いドを鳴らし続けて、民謡 → 律 → 都節 → 琉球 の順に上がって下がる
ex04-さくらさくらの初め: 「さくら さくら のやまも さとも みわたす かぎり」の音と、使う音の枠
ex05-さくらさくらの初めの音
ex06-さくらさくらの音の枠: 使う音 シ ド ミ ファ ラ を、都節のテトラコルド2つ(シ ド ミ、ミ ファ ラ)で見る
ex07-ソーラン節とてぃんさぐぬ花の音階: ソーラン節はラで終わる民謡音階(ラ ド レ ミ ソ)、てぃんさぐぬ花は琉球音階(ド ミ ファ ソ シ)。レは下がるときの経過音

使い方: python s2_4_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from music21 import meter, note, stream

from score import export
from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

C4 = 261.63
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
NUC, MID, RED, BLUE = "#ffb347", "#9ecbff", "#d00000", "#1f5fbf"
NAME = {0: "ド", 1: "レ♭", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 6: "ソ♭", 7: "ソ", 8: "ラ♭", 9: "ラ", 10: "シ♭", 11: "シ"}


def keyboard(ax, n_oct, hi=None, h=3.0):
    """hi は {半音の番号(ド=0): 色}。白鍵には音名を書く。"""
    hi = hi or {}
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


def steps(ax, seq, y, col="#333"):
    """隣どうしの音のあいだに、半音いくつ分かを書く。"""
    for a, b in zip(seq, seq[1:]):
        xa, xb = center(a), center(b)
        ax.annotate("", xy=(xb, y), xytext=(xa, y), arrowprops=dict(arrowstyle="->", color=col, lw=1.8))
        ax.text((xa + xb) / 2, y + 0.2, f"半音{b - a}つ", ha="center", fontsize=10, color=col)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{out}/{name}.png", dpi=120)
    plt.close(fig)


# 4つのテトラコルド: 中間音がドから半音いくつ上か
TETRA = [("民謡のテトラコルド", 3), ("律のテトラコルド", 2), ("都節のテトラコルド", 1), ("琉球のテトラコルド", 4)]

# ex01
fig, axes = plt.subplots(4, 1, figsize=(10, 13))
for ax, (title, m) in zip(axes, TETRA):
    keyboard(ax, 1, hi={0: NUC, 5: NUC, m: MID})
    steps(ax, [0, m, 5], 3.35)
    ax.set_xlim(-0.2, 7.2)
    ax.set_ylim(-0.1, 4.0)
    ax.axis("off")
    ax.set_title(f"{title}: ド {NAME[m]} ファ(中間音はドから半音{m}つ上)", loc="left", fontsize=12)
fig.suptitle("核音(橙)は ドとファ。完全4度(半音5つ)離れた、動かない2つの音\n"
             "そのあいだに中間音(青)が1つ入る。中間音の位置で4種類に分かれる", x=0.02, ha="left", fontsize=13)
save(fig, "ex01-4つのテトラコルド")

# ex02
SCALES = [(t.replace("テトラコルド", "音階"), [0, m, 5, 7, 7 + m, 12]) for t, m in TETRA]
fig, axes = plt.subplots(4, 1, figsize=(10, 13))
for ax, (title, sc) in zip(axes, SCALES):
    keyboard(ax, 1, hi={0: NUC, 5: NUC, 7: NUC, 12: NUC, sc[1]: MID, sc[4]: MID})
    steps(ax, sc, 3.35)
    ax.set_xlim(-0.2, 8.2)
    ax.set_ylim(-0.1, 4.0)
    ax.axis("off")
    ax.set_title(f"{title}: " + " ".join(NAME[s % 12] for s in sc), loc="left", fontsize=12)
fig.suptitle("同じ種類のテトラコルドを、ド〜ファ と ソ〜ド に2つ並べる。ファとソのあいだは全音(半音2つ)\n"
             "橙は核音(ド ファ ソ ド)、青は中間音。どの音階も1オクターブに5つの音", x=0.02, ha="left", fontsize=13)
save(fig, "ex02-4つの音階")


# 音の道具
def tone(freq, sec, amp=1.0):
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(a * np.sin(2 * np.pi * freq * k * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08)


def melody(seq, base=C4):
    """seq は (半音の番号, 秒)。番号が None なら休み。"""
    return np.concatenate([np.zeros(int(RATE * d)) if s is None else tone(base * 2 ** (s / 12), d) for s, d in seq])


def with_drone(mel, drone_f, lead=1.2):
    n = len(mel) + int(RATE * (lead + 1.0))
    y = tone(drone_f, n / RATE, 0.3)
    i = int(RATE * lead)
    y[i:i + len(mel)] += mel
    return y


def write(name, y):
    w = f"{out}/{name}.wav"
    _save(w, y, 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


# ex03: 4つの音階を順に。音階のあいだに1秒あける
parts = []
for _, sc in SCALES:
    seq = [(s, 0.45) for s in sc[:-1]] + [(12, 0.9)] + [(s, 0.45) for s in sc[-2:0:-1]] + [(0, 1.2)]
    parts.append(with_drone(melody(seq), C4 / 2))
    parts.append(np.zeros(RATE))
write("ex03-4つの音階の音", np.concatenate(parts))

# ex04: さくらさくらの初め(階名。ラを主音に近い音として、ミ〜ラ、シ〜ミ の都節の枠で見る)
E4 = 4
SAKURA = [("A", 1), ("A", 1), ("B", 2), ("A", 1), ("A", 1), ("B", 2),
          ("A", 1), ("B", 1), ("C5", 1), ("B", 1), ("A", 1), ("B", 0.5), ("A", 0.5), ("F", 2),
          ("E", 1), ("C", 1), ("E", 1), ("F", 1), ("E", 1), ("E", 0.5), ("C", 0.5), ("B3", 2)]
PITCH = {"B3": "B3", "C": "C4", "E": "E4", "F": "F4", "A": "A4", "B": "B4", "C5": "C5"}
SEMI = {"B3": -1, "C": 0, "E": 4, "F": 5, "A": 9, "B": 11, "C5": 12}
JA = {"B3": "シ", "C": "ド", "E": "ミ", "F": "ファ", "A": "ラ", "B": "シ", "C5": "ド"}
LYR = ["さ", "く", "ら", "さ", "く", "ら", "の", "や", "ま", "も", "さ", "と", "", "も",
       "み", "わ", "た", "す", "か", "ぎ", "", "り"]
s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for (n, d), ly in zip(SAKURA, LYR):
    x = note.Note(PITCH[n], quarterLength=d)
    x.addLyric(JA[n])
    if ly:
        x.addLyric(ly)
    s.append(x)
print(export(s, f"{out}/ex04-さくらさくらの初め", title="さくらさくら(初めの3行。1段目は階名、2段目は歌詞)"))

BEAT = 0.55
mel = melody([(SEMI[n], d * BEAT) for n, d in SAKURA], base=C4)
write("ex05-さくらさくらの初めの音", with_drone(mel, C4 * 2 ** (-3 / 12) / 2))  # 低いラを鳴らし続ける

# ex06: さくらさくらの音を鍵盤に。低いシ(ドより下)から見せるため、3オクターブ描いて、半音の番号に +12 する
fig, ax = plt.subplots(figsize=(13, 6.5))
keyboard(ax, 3, hi={s + 12: NUC for s in [-1, 4, 9, 11]} | {s + 12: MID for s in [0, 5, 12]})
steps(ax, [-1 + 12, 0 + 12, 4 + 12], 3.35, BLUE)
steps(ax, [4 + 12, 5 + 12, 9 + 12], 3.75, RED)
ax.set_xlim(5.8, 15.2)
ax.set_ylim(-0.1, 4.3)
ax.axis("off")
ax.set_title("さくらさくらの初めの3行で使う音: シ ド ミ ファ ラ シ ド(左端のシは、ドより下のシ)\n"
             "低いシ〜ミ(青の矢印)と ミ〜ラ(赤の矢印)を枠にする。橙は核音、水色は中間音\n"
             "どちらの枠も、中間音が枠の下から半音1つ上 ＝ 都節のテトラコルド。上のシ ド も、枠の下の2音と同じ並び",
             loc="left", fontsize=12)
save(fig, "ex06-さくらさくらの音の枠")

# ex07
fig, axes = plt.subplots(2, 1, figsize=(12, 8.5))
ax = axes[0]
sc = [9, 12, 14, 16, 19, 21]  # ラ ド レ ミ ソ ラ(ラから1オクターブ)
keyboard(ax, 2, hi={9: NUC, 14: NUC, 16: NUC, 21: NUC, 12: MID, 19: MID})
steps(ax, sc, 3.35)
ax.set_xlim(4.8, 13.2)
ax.set_ylim(-0.1, 4.0)
ax.axis("off")
ax.set_title("ソーラン節: 民謡音階(ラ ド レ ミ ソ)。ラで終わる\n"
             "ラ〜レ と ミ〜ラ が枠(橙)。中間音(水色)は、どちらも枠の下から半音3つ上 ＝ 民謡のテトラコルド", loc="left", fontsize=12)
ax = axes[1]
sc = [0, 4, 5, 7, 11, 12]
keyboard(ax, 1, hi={0: NUC, 5: NUC, 7: NUC, 12: NUC, 4: MID, 11: MID, 2: "#cccccc"})
steps(ax, sc, 3.35)
ax.set_xlim(-0.2, 8.2)
ax.set_ylim(-0.1, 4.0)
ax.axis("off")
ax.set_title("てぃんさぐぬ花: 琉球音階(ド ミ ファ ソ シ)\n"
             "中間音(水色)は、枠の下から半音4つ上 ＝ 琉球のテトラコルド。灰色のレは、下がるときに通る音(経過音)", loc="left", fontsize=12)
save(fig, "ex07-ソーラン節とてぃんさぐぬ花の音階")
print("ok")
