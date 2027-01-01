"""段階3-7(#216)の完成: 案B(途中で、低い太鼓と高い太鼓の役割を入れ替える)。

ex28-モチーフの楽譜(12/8拍子)、ex29-完成の形(図)、ex30-完成の音(ex26 と同じ音)
使い方: python s3_7_final.py <出力フォルダ>(先に s3_7_motif.py を実行する)
"""
import shutil
import sys

from matplotlib.patches import Rectangle
from music21 import clef, meter, note, stream, tie

from s3_7_lecture_parts import BELL7, FOUR, SIX
from s3_7_motif import BROWN, GREEN, MOTIF
from score import export
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"

m = stream.Measure(number=1)
m.append(clef.TrebleClef())
m.append(meter.TimeSignature("12/8"))
for k, (p, semi, _) in enumerate(MOTIF):
    q = MOTIF[k + 1][0] if k < 7 else 12
    cut = [x for x in range(p + 1, q) if x % 3 == 0]  # 拍をまたぐ音は、拍の頭で分けてタイでつなぐ
    edge = [p] + cut + [q]
    for j, (a, b) in enumerate(zip(edge, edge[1:])):
        n = note.Note(quarterLength=(b - a) / 2)
        n.pitch.midi = 60 + semi
        if cut:
            n.tie = tie.Tie("start" if j == 0 else "stop")
        m.insert(a / 2, n)
s = stream.Part([m])
print([str(p).split("/")[-1] for p in export(s, f"{out}/ex28-モチーフの楽譜", title="1周の旋律(8分の12拍子)")])

fig, axs = plt.subplots(2, 1, figsize=(14, 9.4))
for ax, lo, hi, tl, th, t, note_ in (
    (axs[0], FOUR, SIX, 4, 6, "1〜4周目と、9〜12周目　低い太鼓が4つ、高い太鼓が6つ", "低い太鼓を拍にすると、1周は4拍。高い太鼓は、その上に重なる6つ"),
    (axs[1], SIX, FOUR, 6, 4, "5〜8周目　低い太鼓が6つ、高い太鼓が4つ", "低い太鼓を拍にすると、1周は6拍。高い太鼓は、その上に重なる4つ")):
    ax.text(0, 5.75, t, fontsize=14.5, fontweight="bold")
    for p in lo:
        ax.add_patch(Rectangle((p, 0.55), 1, 4.65, facecolor="#eaf0fb", zorder=0))
    for k, (p, semi, nm) in enumerate(MOTIF):
        q = MOTIF[k + 1][0] if k < 7 else 12
        ax.add_patch(Rectangle((p + 0.03, 3.35 + semi * 0.2), q - p - 0.06, 0.34, facecolor=GREEN))
        ax.text(p + (q - p) / 2, 3.52 + semi * 0.2, nm, ha="center", va="center", color="white", fontsize=12)
    for y, lab, pos, c, h in ((2.45, "ベル", BELL7, "#8a7a2f", 0.55), (1.65, f"高い太鼓({th}つ)", hi, BROWN, 0.5), (0.65, f"低い太鼓({tl}つ)", lo, DARK, 0.8)):
        for i in range(12):
            on = i in pos
            ax.add_patch(Rectangle((i + 0.03, y), 0.94, h, facecolor=c if on else "white", edgecolor="#bbb"))
            if on and lab.startswith(("高", "低")):
                ax.text(i + 0.5, y + h / 2, str(pos.index(i) + 1), ha="center", va="center", color="white", fontsize=13)
        ax.text(-0.2, y + h / 2, lab, ha="right", va="center", fontsize=12.5)
    ax.text(-0.2, 4.2, "モチーフ", ha="right", va="center", fontsize=12.5)
    ax.text(0, 0.2, note_, fontsize=13, va="center")
    for i in range(12):
        ax.text(i + 0.5, 5.35, str(i + 1), ha="center", va="center", fontsize=11, color="#777")
    ax.set_xlim(-2.2, 12.1), ax.set_ylim(0, 6.1), ax.axis("off")
fig.savefig(f"{out}/ex29-完成の形.png", dpi=130, bbox_inches="tight")
for e in ("wav", "mp3"):
    shutil.copy(f"{out}/ex26-案B-低い太鼓を入れ替える音.{e}", f"{out}/ex30-完成の音.{e}")
