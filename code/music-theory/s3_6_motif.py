"""段階3-6(#215)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)に、16拍で1周する周期を付ける。

四分音符 = 90。モチーフは8分音符8つで4拍。4回(元、元、4度上に移した形、元)で16拍 = ティーンタールの1周(約10.7秒)。
案B(完成): 旋律をレヘラ(くり返して場所を示す旋律)にし、タブラが型を離れて変奏する。4周と、最後のサム
  1周目 型(テーカー。1拍に1打) / 2周目 変奏1(1拍に2打) / 3周目 変奏2(1拍に4打) / 4周目 3拍目からティハイ(5拍の句を3回)
  変奏1と2は、9〜12拍目で低い太鼓を鳴らさない(型は10〜13拍目)
案A(太鼓だけが場所を示す)と案C(ドラムセットで作る)は、言葉の案だけで、音は作っていない。
ex15-モチーフの楽譜、ex16-完成の形(図)、ex17-完成の音。12平均律。太鼓の音は合成(tabla.py)。変奏と句は、この回のために作った
使い方: python s3_6_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import Track, hz
from stage3_overview import DARK, GRAY, RED, plt
from tabla import BOL, LOW, reed

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN = "#e08a00", "#2f8f4e"
MOTIF, UP = [0, 7, 5, 4, 2, 5, 4, 7], [0, 0, 5, 0]
THEKA = "ダー ディン ディン ダー ダー ディン ディン ダー ダー ティン ティン ター ター ディン ディン ダー".split()
V1, V1K = "ダー テ テ ダー テ テ ダー ナ".split(), "ター テ テ ター テ テ ター ナ".split()
V2, V2K = "ダー テ テ ダー テ テ ダー ダー テ テ ダー ゲ ティン ナ ゲ ナ".split(), "ター テ テ ター テ テ ター ター テ テ ター テ ティン ナ テ ナ".split()
PHRASE = [(i / 4, b) for i, b in enumerate("ダー テ テ ダー テ テ ダー ゲ ティン ナ ゲ ナ".split())] + [(3, "ナ"), (4, "ダー")]  # 5拍
TIHAI = 2  # 4周目の3拍目から


def even(bols, step):
    return [(i * step, b) for i, b in enumerate(bols)]


CYCLES = [
    ("1周目　型(テーカー)。1拍に1打", even(THEKA, 1)),
    ("2周目　変奏。1拍に2打", even(V1 + V1 + V1K + V1, 1 / 2)),
    ("3周目　変奏。1拍に4打", even(V2 + V2 + V2K + V2, 1 / 4)),
    ("4周目　3拍目からティハイ。5拍の句を3回くり返し、次のサムに着く", even(THEKA[:2], 1) + [(TIHAI + k * 5 + p, b) for k in range(3) for p, b in PHRASE]),
]
assert max(p for p, _ in CYCLES[3][1]) == 16 and all(p < 16 for _, c in CYCLES[:3] for p, _ in c)
assert not [p for _, c in CYCLES[1:3] for p, b in c if 8 <= p < 12 and b in LOW]

if __name__ == "__main__":
    from music21 import clef, meter, note, stream

    from score import export
    s = stream.Stream()
    s.append(clef.TrebleClef())
    s.append(meter.TimeSignature("4/4"))
    for b, up in enumerate(UP):
        for j, m in enumerate(MOTIF):
            n = note.Note(quarterLength=0.5)
            n.pitch.midi = 60 + m + up
            if n.pitch.name == "A#":
                n.pitch = n.pitch.getEnharmonic()
            s.insert(b * 4 + j / 2, n)
    print([str(p).split("/")[-1] for p in export(s, f"{out}/ex15-モチーフの楽譜", title="1周の旋律(16拍。4小節に分けて書いた)")])

    # ---- 図 ----
    fig, ax = plt.subplots(figsize=(15, 11.5))
    for k, (title, hits) in enumerate(CYCLES):
        y = 9.6 - k * 3.1
        ax.text(0, y + 2.12, title, fontsize=13.5, fontweight="bold")
        ax.add_patch(Rectangle((8, y - 0.05), 4, 2.0, facecolor="#eeeeee", zorder=0))
        for i in range(16):
            ax.plot([i] * 2, [y - 0.05, y + 1.95], color="#555" if i % 4 == 0 else "#d5d5d5", lw=1.4 if i % 4 == 0 else 0.8, zorder=1)
            ax.text(i + 0.06, y - 0.27, str(i + 1), fontsize=10.5, va="center", color=RED if i == 0 else "#555", fontweight="bold" if i == 0 else None)
        for b, up in enumerate(UP):
            for j, m in enumerate(MOTIF):
                ax.add_patch(Rectangle((b * 4 + j / 2 + 0.02, y + 1.12 + (m + up) * 0.055), 0.45, 0.13, facecolor=GREEN, zorder=3))
        for p, b in hits:
            for on, yy, c in ((b != "ゲ", y + 0.56, ORANGE), (b in LOW, y + 0.04, DARK)):
                if on:
                    ax.add_patch(Rectangle((p + 0.02, yy), 0.15, 0.42, facecolor=RED if p == 16 else c, zorder=3))
        for yy, t in ((y + 1.5, "旋律"), (y + 0.77, "高い太鼓"), (y + 0.25, "低い太鼓")):
            ax.text(-0.15, yy, t, ha="right", va="center", fontsize=11.5)
        if k == 3:
            ax.add_patch(Rectangle((16.02, y + 1.12), 0.45, 0.13, facecolor=RED, zorder=3))
            ax.plot([16] * 2, [y - 0.05, y + 1.95], color=RED, lw=1.8)
            ax.text(16.06, y - 0.27, "次の1拍目(サム)", fontsize=10.5, va="center", color=RED, fontweight="bold")
            for q in range(3):
                a = TIHAI + q * 5
                ax.annotate("", (a, y - 0.55), (a + 4.95 if q < 2 else 16.2, y - 0.55), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
                ax.text(a + 2.45, y - 0.8, f"{q + 1}回目(5拍)", ha="center", va="center", fontsize=11.5, color=RED)
    ax.text(0, 12.25, "4周とも、旋律は同じ。灰色はカーリーの区切り(9〜12拍目)で、旋律が4度上に移る", fontsize=12.5, color="#333")
    ax.set_xlim(-1.6, 18.2)
    ax.set_ylim(-0.75, 12.6)
    ax.axis("off")
    fig.savefig(f"{out}/ex16-完成の形.png", dpi=130, bbox_inches="tight")

    # ---- 音 ----
    t = Track(90)
    for k, (title, hits) in enumerate(CYCLES):
        print(title, round(k * 16 * t.beat, 1), "秒から")
        for b, up in enumerate(UP):
            for j, m in enumerate(MOTIF):
                t.add(reed(hz(m + up), t.beat / 2 * 0.94), k * 16 + b * 4 + j / 2, 0.26 if b == j == 0 else 0.21)
        for p, b in hits:
            t.add(BOL[b], k * 16 + p, 0.85 if p in (0, 16) else 0.62 if p % 1 == 0 else 0.48)
    print("ティハイ", round((48 + TIHAI) * t.beat, 1), "秒から。最後のサム", round(64 * t.beat, 1), "秒")
    t.add(reed(hz(0), 2.0), 64, 0.28)
    t.save(f"{out}/ex17-完成の音.wav")
