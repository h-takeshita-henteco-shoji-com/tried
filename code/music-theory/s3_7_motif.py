"""段階3-7(#216)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)に、ポリリズムのドラムを付ける。

1周は12の刻みで2.4秒(1刻み0.2秒。4つに分けると1分に100拍)。モチーフは1周に1回。8つの音のうち7つをベルの標準の型と同じ位置に、
残りの1つ(レ)を、4つの刻みと6つの刻みの両方が鳴る7つ目の刻みに置く。旋律は、3つの案とも全周で同じ。
案A 刻みを1つずつ重ねる: 低い太鼓4つ → 手拍子6つ → ベル → ガラガラと高い太鼓(14周)
案B 途中で、低い太鼓と高い太鼓を入れ替える: 低い4つと高い6つ → 低い6つと高い4つ → 元に戻る(各4周)
案C 3対2以外の比へ広げる: 2対3 → 3対4 → 3対4対5 → 3対4対5対7 → 2対3(3、3、3、4、3周)
ex24-モチーフの置き方、ex25-案A、ex26-案B、ex27-案C(それぞれ図と音)。12平均律。音は合成(drums.py、ewe.py、tabla.py)
使い方: python s3_7_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import Track, hz, pluck
from ewe import BELL, BELL_LOW, CLAVE, FOOT, HIGH3, KAGAN, LOW2, RATTLE_D, RATTLE_U, _drum
from s3_7_lecture_parts import BELL7, FOUR, KAG, RUP, SIX
from stage3_overview import DARK, RED, plt
from tabla import CLAP

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, PURPLE, BROWN, INK = "#e08a00", "#2f8f4e", "#7a4fb0", "#b5453c", "#444444"
MOTIF = list(zip((0, 2, 4, 5, 6, 7, 9, 11), (0, 7, 5, 4, 2, 5, 4, 7), "ド ソ ファ ミ レ ファ ミ ソ".split()))
LOW, HIGH = _drum(95, 12, 0.12), _drum(480, 22, 0.25)
assert {p for p, _, _ in MOTIF} - {6} == set(BELL7)


def melody(t, cycles, gain=0.42):
    for c in range(cycles):
        for k, (p, m, _) in enumerate(MOTIF):
            q = MOTIF[k + 1][0] if k < 7 else 12
            t.add(pluck(hz(m), (q - p) / 12 * t.beat), c + p / 12, gain * (1.15 if k == 0 else 1))
    t.add(pluck(hz(0), 1.6), cycles, gain * 1.1)


def put(t, c0, c1, x, pos, g, n=12):
    for c in range(c0, c1):
        for p in pos:
            t.add(x, c + p / n, g * (1.15 if p == 0 else 1))


def div(t, c0, c1, x, n, g):
    put(t, c0, c1, x, range(n), g, n)


def timeline(title, rows, secs, total, name, note):
    """横は周の数。rows: (名前, 色, [(始まりの周, 終わりの周, 文字)])"""
    fig, ax = plt.subplots(figsize=(14.5, 1.9 + 0.62 * len(rows)))
    H = len(rows) * 0.62
    ax.text(0, H + 0.95, title, fontsize=14.5, fontweight="bold")
    for k, (lab, c, bars) in enumerate(rows):
        y = H - (k + 1) * 0.62
        ax.text(-0.15, y + 0.25, lab, ha="right", va="center", fontsize=12.5)
        for a, b, tx in bars:
            ax.add_patch(Rectangle((a + 0.03, y), b - a - 0.06, 0.5, facecolor=c))
            ax.text((a + b) / 2, y + 0.25, tx, ha="center", va="center", fontsize=11.5, color="white")
    for a, lab in secs:
        ax.plot([a, a], [-0.05, H + 0.15], color=RED, lw=1.8)
        ax.text(a + 0.05, H + 0.35, f"{lab}　{a * 2.4:.0f}秒" if a else f"{lab}　0秒", fontsize=11.5, color=RED, va="center")
    ax.text(0, -0.4, note, fontsize=12.5, va="center")
    ax.set_xlim(-total * 0.17, total + 0.1), ax.set_ylim(-0.65, H + 1.35), ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    # ---- ex24 ----
    fig, ax = plt.subplots(figsize=(14, 6.4))
    for i in range(12):
        ax.text(i + 0.5, 5.9, str(i + 1), ha="center", va="center", fontsize=11.5, color="#666")
    for k, (p, m, nm) in enumerate(MOTIF):
        q = MOTIF[k + 1][0] if k < 7 else 12
        ax.add_patch(Rectangle((p + 0.03, 3.5 + m * 0.24), q - p - 0.06, 0.36, facecolor=RED if p == 6 else GREEN))
        ax.text(p + (q - p) / 2, 3.68 + m * 0.24, nm, ha="center", va="center", color="white", fontsize=12.5)
    for y, t, pos, c in ((2.5, "ベルの標準の型", BELL7, "#8a7a2f"), (1.6, "4つに分ける刻み", FOUR, DARK), (0.7, "6つに分ける刻み", SIX, ORANGE)):
        for i in range(12):
            ax.add_patch(Rectangle((i + 0.03, y), 0.94, 0.6, facecolor=c if i in pos else "white", edgecolor="#bbb"))
        ax.text(-0.2, y + 0.3, t, ha="right", va="center", fontsize=12.5)
    ax.text(-0.2, 4.5, "モチーフ", ha="right", va="center", fontsize=12.5)
    ax.text(0, 0.2, "緑の7音は、ベルと同じ位置。赤のレだけは、4つの刻みと6つの刻みがそろう、7番の目盛りに置いた", fontsize=12.5, va="center")
    ax.set_xlim(-2.4, 12.1), ax.set_ylim(0, 6.2), ax.axis("off")
    fig.savefig(f"{out}/ex24-モチーフの置き方.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    # ---- 案A ----
    n = 14
    timeline("案A　基準の4拍を変えず、刻みを1つずつ重ねる",
             [("モチーフ", GREEN, [(0, n, "全周で同じ")]), ("ガラガラ", PURPLE, [(10, n, "ベルの間も埋める")]), ("高い太鼓", BROWN, [(10, n, "拍の後ろの2刻み")]), ("ベル", "#8a7a2f", [(6, n, "標準の型(7打)")]), ("手拍子", ORANGE, [(2, n, "6つに分ける")]), ("低い太鼓", DARK, [(0, n, "4つに分ける(基準の拍)")])],
             [(0, "4つ"), (2, "＋6つ"), (6, "＋ベル"), (10, "＋ガラガラと高い太鼓")], n, "ex25-案A-刻みを重ねる", "低い太鼓は、最後まで変わらない")
    t = Track(25)
    melody(t, n)
    put(t, 0, n, FOOT, FOUR, 0.95), put(t, 2, n, CLAP, SIX, 0.38), put(t, 6, n, BELL, BELL7[1:], 0.3), put(t, 6, n, BELL_LOW, (0,), 0.34)
    put(t, 10, n, RATTLE_D, BELL7, 0.24), put(t, 10, n, RATTLE_U, RUP, 0.14), put(t, 10, n, KAGAN, KAG, 0.24)
    for x, g in ((FOOT, 1.0), (CLAP, 0.4), (BELL_LOW, 0.34), (RATTLE_D, 0.24)):
        t.add(x, n, g)
    t.save(f"{out}/ex25-案A-刻みを重ねる音.wav")

    # ---- 案B ----
    timeline("案B　途中で、低い太鼓と高い太鼓の役割を入れ替える",
             [("モチーフ", GREEN, [(0, 12, "全周で同じ")]), ("ベル", "#8a7a2f", [(0, 12, "標準の型(7打)。全周で同じ")]), ("高い太鼓", BROWN, [(0, 4, "6つに分ける"), (4, 8, "4つに分ける"), (8, 12, "6つに分ける")]), ("低い太鼓", DARK, [(0, 4, "4つに分ける"), (4, 8, "6つに分ける"), (8, 12, "4つに分ける")])],
             [(0, "低い4つ"), (4, "低い6つ"), (8, "低い4つ")], 12, "ex26-案B-低い太鼓を入れ替える", "打つ位置は、ずっと同じ。4つの側と6つの側の、どちらが低い音かだけを変える")
    t = Track(25)
    melody(t, 12)
    put(t, 0, 12, BELL, BELL7[1:], 0.26), put(t, 0, 12, BELL_LOW, (0,), 0.3)
    for a, lo, hi in ((0, FOUR, SIX), (4, SIX, FOUR), (8, FOUR, SIX)):
        put(t, a, a + 4, LOW, lo, 0.95), put(t, a, a + 4, HIGH, hi, 0.36)
    t.add(LOW, 12, 1.0), t.add(HIGH, 12, 0.36), t.add(BELL_LOW, 12, 0.3)
    t.save(f"{out}/ex26-案B-低い太鼓を入れ替える音.wav")

    # ---- 案C ----
    S = {2: (FOOT, 1.0, INK, "2(とても低い太鼓)"), 3: (LOW2, 0.7, DARK, "3(中くらいの太鼓)"), 4: (HIGH3, 0.42, GREEN, "4(高い太鼓)"), 5: (BELL, 0.28, ORANGE, "5(鉄のベル)"), 7: (CLAVE, 0.26, PURPLE, "7(木の棒)")}
    SEC = [(0, 3, (2, 3)), (3, 6, (3, 4)), (6, 9, (3, 4, 5)), (9, 13, (3, 4, 5, 7)), (13, 16, (2, 3))]
    timeline("案C　3対2以外の比へ、広げていく",
             [("モチーフ", "#8a8a8a", [(0, 16, "全周で同じ")])] + [(S[m][3], S[m][2], [(a, b, f"{m}つに分ける") for a, b, c in SEC if m in c]) for m in (7, 5, 4, 3, 2)],
             [(a, "対".join(map(str, c))) for a, b, c in SEC], 16, "ex27-案C-比を広げる", "3つに分ける刻みだけが、最初から最後まで続く")
    t = Track(25)
    melody(t, 16)
    for a, b, c in SEC:
        for m in c:
            div(t, a, b, S[m][0], m, S[m][1])
    t.add(FOOT, 16, 1.0), t.add(LOW2, 16, 0.7)
    t.save(f"{out}/ex27-案C-比を広げる音.wav")
