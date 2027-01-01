"""段階3-8(#217)の完成: 案B(コパニツァの11拍子で、3小節ごとに速くする)。

ex28-モチーフの楽譜(11/8拍子)、ex29-完成の形(1小節の長さを、秒の幅で6段並べた図)、ex30-完成の音(ex25 と同じ音)
使い方: python s3_8_final.py <出力フォルダ>(s3_8_motif.py の計算も一緒に実行される)
"""
import shutil
import sys

from matplotlib.patches import Rectangle
from music21 import clef, meter, note, stream

from s3_8_motif import G11, H11, PITCH, POS11, U, notes
from score import export
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"

m = stream.Measure(number=1)
m.append([clef.TrebleClef(), meter.TimeSignature("11/8")])
for p, w, semi, _ in notes(POS11, 11):
    g = max(k for k in range(5) if H11[k] <= p)
    n = note.Note(quarterLength=w / 2)
    n.pitch.midi = 60 + semi
    if w == 1:
        pos = p - H11[g]
        n.beams.fill("eighth", type="start" if pos == 0 else "stop" if pos == G11[g] - 1 else "continue")
    if p in H11:
        n.lyric = str(g + 1)
    if g == 2:
        n.style.color = "#d00000"
        if n.lyrics:
            n.lyrics[0].style.color = "#d00000"
    m.insert(p / 2, n)
print([str(x).split("/")[-1] for x in export(stream.Part([m]), f"{out}/ex28-モチーフの楽譜", title="1小節の旋律(8分の11拍子)")])

K = 4.6  # 1秒の幅
fig, ax = plt.subplots(figsize=(14.5, 8.2))
ax.text(0, 7.35, "1小節の長さ。分け方(短・短・長・短・短)は変えずに、速くする", fontsize=15.5, fontweight="bold")
at = 0.0
for s, u in enumerate(U):
    y = 6.1 - s * 1.08
    for k, (a, w) in enumerate(zip(H11, G11)):
        ax.add_patch(Rectangle((a * u * K + 0.02, y), w * u * K - 0.04, 0.72, facecolor=RED if w == 3 else DARK))
        ax.text((a + w / 2) * u * K, y + 0.36, "長い" if w == 3 else "短い", ha="center", va="center", color="white", fontsize=13)
    ax.text(-0.25, y + 0.36, f"{s * 3 + 1}〜{s * 3 + 3}小節目\n({at:.1f}秒から)", ha="right", va="center", fontsize=12.5)
    ax.text(11 * u * K + 0.2, y + 0.36, f"{11 * u:.1f}秒" + ("　旋律と低い音だけ" if s == 0 else "　太鼓が入る" if s == 1 else ""), va="center", fontsize=13)
    at += 33 * u
ax.text(0, 0.2, f"短い拍は {2 * U[0]:.2f}秒から{2 * U[-1]:.2f}秒へ、長い拍は {3 * U[0]:.2f}秒から{3 * U[-1]:.2f}秒へ。長い拍は、いつも短い拍の1.5倍", fontsize=13.5, va="center")
ax.set_xlim(-2.4, 18), ax.set_ylim(0, 7.8), ax.axis("off")
fig.savefig(f"{out}/ex29-完成の形.png", dpi=130, bbox_inches="tight")
for e in ("wav", "mp3"):
    shutil.copy(f"{out}/ex25-案B-コパニツァの音.{e}", f"{out}/ex30-完成の音.{e}")
