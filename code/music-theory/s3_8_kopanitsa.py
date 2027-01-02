"""段階3-8(#217): コパニツァの11拍(2+2+3+2+2)を、楽譜と図で見る。

曲の旋律は写していない。旋律(ド レ ミ ファ ソ ファ ミ レ ド レ ミ …)は、この回のために作った。
ex03-コパニツァの拍の楽譜: 8分の11拍子で2小節。数字は、5つの拍。赤が長い拍
ex04-コパニツァの拍の図: 11の目盛りと、5つの拍(短・短・長・短・短)
ex05-コパニツァの拍の音: ゆっくり2小節(1目盛り0.3秒) → 太鼓だけ、速く4小節(0.14秒) → 旋律と太鼓、速く8小節
使い方: python s3_8_kopanitsa.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle
from music21 import clef, duration, meter, note, stream

from drums import HAT, Track, hz, pluck
from ewe import FOOT, KAGAN
from score import export
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
GROUP = (2, 2, 3, 2, 2)
START = [sum(GROUP[:i]) for i in range(5)]
MEL = [[0, 2, 4, 2, 5, 4, 2, 4, 2, 0, 2], [4, 5, 7, 5, 9, 7, 5, 4, 2, 0, 0]]  # 中央のドから半音いくつか。2小節
NAMES = {0: "C4", 2: "D4", 4: "E4", 5: "F4", 7: "G4", 9: "A4"}

p = stream.Part()
for b, bar in enumerate(MEL):
    m = stream.Measure(number=b + 1)
    if b == 0:
        m.append([clef.TrebleClef(), meter.TimeSignature("11/8")])
    for i, x in enumerate(bar):
        n = note.Note(NAMES[x], quarterLength=0.5)
        g = max(k for k in range(5) if START[k] <= i)
        pos = i - START[g]
        n.beams.fill("eighth", type="start" if pos == 0 else "stop" if pos == GROUP[g] - 1 else "continue")
        if pos == 0:
            n.lyric = str(g + 1)
        if g == 2:
            n.style.color = "#d00000"
            if pos == 0:
                n.lyrics[0].style.color = "#d00000"
        m.append(n)
    p.append(m)
print([str(x).split("/")[-1] for x in export(stream.Score([p]), f"{out}/ex03-コパニツァの拍の楽譜", title="11拍を、2・2・3・2・2 に分ける")])

fig, ax = plt.subplots(figsize=(14, 4.9))
for i in range(11):
    ax.add_patch(Rectangle((i + 0.03, 3.1), 0.94, 0.7, facecolor="#eeeeee", edgecolor="#bbb"))
    ax.text(i + 0.5, 3.45, str(i + 1), ha="center", va="center", fontsize=13, color="#444")
for k, (a, w) in enumerate(zip(START, GROUP)):
    c = RED if w == 3 else DARK
    ax.add_patch(Rectangle((a + 0.03, 1.7), w - 0.06, 0.95, facecolor=c))
    ax.text(a + w / 2, 2.17, f"{k + 1}　{'長い' if w == 3 else '短い'}", ha="center", va="center", fontsize=15, color="white", fontweight="bold")
ax.text(-0.2, 3.45, "11の目盛り", ha="right", va="center", fontsize=13)
ax.text(-0.2, 2.17, "踊る人の拍(5つ)", ha="right", va="center", fontsize=13)
ax.text(0, 1.1, "11まで数えずに、短・短・長・短・短の、5つの拍として感じる", fontsize=13.5)
ax.text(0, 0.5, "長い拍は、短い拍の1.5倍(3目盛りと2目盛り)", fontsize=13.5)
ax.set_xlim(-2.6, 11.1), ax.set_ylim(0.2, 4.1), ax.axis("off")
fig.savefig(f"{out}/ex04-コパニツァの拍の図.png", dpi=140, bbox_inches="tight")

t = Track(60)  # 1拍 = 1秒として、秒で置く


def bar(at, u, b, mel=True, tick=False):
    for i in range(11):
        head = i in START
        t.add(FOOT if head else KAGAN, at + i * u, (1.0 if i in (0, 4) else 0.75) if head else 0.2)
        if tick:
            t.add(HAT, at + i * u, 0.25)
        if mel:
            t.add(pluck(hz(MEL[b % 2][i] + 12), u * 0.9), at + i * u, 0.45 if head else 0.3)


at, marks = 0.0, []
for n, u, mel in ((2, 0.3, True), (4, 0.14, False), (8, 0.14, True)):
    marks.append(round(at, 1))
    for b in range(n):
        bar(at, u, b, mel)
        at += 11 * u
    at += 0 if not mel else 0.8
t.add(FOOT, at - 0.8, 1.0), t.add(pluck(hz(12), 1.2), at - 0.8, 0.45)
print(marks, round(at, 1))
t.save(f"{out}/ex05-コパニツァの拍の音.wav")
