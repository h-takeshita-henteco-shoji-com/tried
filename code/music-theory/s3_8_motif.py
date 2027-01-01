"""段階3-8(#217)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、変拍子かポリメーターに置く。4つの案。

案A 4分の5拍子(3・2): 前の3拍に4音、後ろの2拍に4音。伴奏とドラムも3・2(16小節)
案B 8分の11拍子(2・2・3・2・2): 長い拍に ファ ミ レ の3音。3小節ごとに速くする(18小節)
案C 旋律は5拍でひと回り、ドラムは4分の4拍子。20拍でそろう(4周)
案C2 手は4分の4拍子、足は旋律と同じ5拍。20拍でそろう(4周)
ex24〜ex27(それぞれ図と音)。12平均律。音は合成(drums.py、ewe.py)
使い方: python s3_8_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle

from drums import HAT, KICK, SNARE, Track, hz, pluck
from ewe import FOOT, KAGAN
from s3_8_all_sounds import CHIME
from stage3_overview import DARK, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, GRAY = "#e08a00", "#2f8f4e", "#888888"
PITCH = (0, 7, 5, 4, 2, 5, 4, 7)
NAME = "ド ソ ファ ミ レ ファ ミ ソ".split()
POS5 = (0, 2, 4, 5, 6, 7, 8, 9)  # 8分音符10個の中の位置
POS11 = (0, 2, 4, 5, 6, 7, 9, 10)  # 8分音符11個の中の位置
G11, H11 = (2, 2, 3, 2, 2), (0, 2, 4, 7, 9)


def notes(pos, n):
    return [(p, (pos[k + 1] if k < 7 else n) - p, PITCH[k], NAME[k]) for k, p in enumerate(pos)]


def cells(ax, y, n, hit, lab, h=0.6, u=1.0):
    """hit(i) は色か None"""
    for i in range(n):
        ax.add_patch(Rectangle((i * u + 0.03 * u, y), 0.94 * u, h, facecolor=hit(i) or "#f1f1f1"))
    ax.text(-0.25, y + h / 2, lab, ha="right", va="center", fontsize=13)


def done(fig, ax, w, h, name):
    ax.set_xlim(-w * 0.19, w + 0.15), ax.set_ylim(-0.35, h), ax.axis("off")
    fig.savefig(f"{out}/{name}.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def one_bar(title, pos, n, group, rows, foot, name):
    """1小節の図。上に旋律、下に打楽器"""
    H = len(rows) * 0.8 + 0.5
    fig, ax = plt.subplots(figsize=(14, 4.9 + 0.5 * len(rows)))
    ax.text(0, H + 4.1, title, fontsize=15.5, fontweight="bold")
    a = 0
    for k, g in enumerate(group):
        c = RED if g == max(group) else DARK
        ax.add_patch(Rectangle((a + 0.03, H + 3.05), g - 0.06, 0.6, facecolor=c))
        ax.text(a + g / 2, H + 3.35, foot[0][k], ha="center", va="center", color="white", fontsize=13.5, fontweight="bold")
        ax.plot([a, a], [0.4, H + 3.0], color="#999", lw=1.2, ls=":")
        a += g
    for p, w, m, nm in notes(pos, n):
        ax.add_patch(Rectangle((p + 0.03, H + 0.2 + m * 0.29), w - 0.06, 0.45, facecolor=GREEN))
        ax.text(p + w / 2, H + 0.42 + m * 0.29, nm, ha="center", va="center", color="white", fontsize=13)
    ax.text(-0.25, H + 1.3, "モチーフ", ha="right", va="center", fontsize=13)
    for k, (lab, hit) in enumerate(rows):
        cells(ax, H - 0.8 * (k + 1), n, hit, lab)
    ax.text(0, 0.05, foot[1], fontsize=13.5, va="center")
    done(fig, ax, n, H + 4.6, name)


def twenty(title, rows, foot, name):
    """20拍(8分音符40個)の図。旋律は5拍が4回"""
    u, H = 0.5, len(rows) * 0.8 + 0.5
    fig, ax = plt.subplots(figsize=(16, 4.4 + 0.5 * len(rows)))
    ax.text(0, H + 3.75, title, fontsize=15.5, fontweight="bold")
    for r in range(4):
        c = GREEN if r % 2 == 0 else ORANGE
        for p, w, m, nm in notes(POS5, 10):
            x = (r * 10 + p) * u
            ax.add_patch(Rectangle((x + 0.02, H + 0.2 + m * 0.24), w * u - 0.04, 0.42, facecolor=c))
            ax.text(x + w * u / 2, H + 0.41 + m * 0.24, nm, ha="center", va="center", color="white", fontsize=9.5 if nm == "ファ" else 11)
        ax.text(r * 5 + 2.5, H + 2.65, f"モチーフ {r + 1}回目(5拍)", ha="center", fontsize=12.5, color=c, fontweight="bold")
    ax.text(-0.25, H + 1.2, "モチーフ", ha="right", va="center", fontsize=13)
    for k, (lab, hit) in enumerate(rows):
        cells(ax, H - 0.8 * (k + 1), 40, hit, lab, u=u)
    for b in range(6):
        ax.plot([b * 4] * 2, [0.45, H + 0.1], color="#111", lw=1.8)
        if b < 5:
            ax.text(b * 4 + 2, 0.28, f"{b + 1}小節目", ha="center", va="center", fontsize=12)
    for x in (0, 20):
        ax.plot([x, x], [0.45, H + 3.05], color=RED, lw=2.6)
        ax.text(x, H + 3.15, "そろう", ha="center", fontsize=12.5, color=RED)
    ax.text(0, -0.2, foot, fontsize=13.5, va="center")
    done(fig, ax, 20, H + 4.2, name)


def put_mel(t, at, pos, n, u=1.0, g=0.42, heads=(0,)):
    for p, w, m, _ in notes(pos, n):
        t.add(pluck(hz(m + 12), w * u * t.beat * 0.95), at + p * u, g * (1.15 if p in heads else 0.9))


# ---- 案A ----
one_bar("案A　4分の5拍子。5拍を、3拍と2拍に分ける", POS5, 10, (6, 4),
        [("伴奏(低い音)", lambda i: DARK if i in (0, 6) else None), ("伴奏(和音)", lambda i: "#7a4fb0" if i in (3, 4, 8) else None), ("シンバル", lambda i: GRAY if i % 2 == 0 or i == 9 else None), ("スネア", lambda i: "#b5453c" if i in (4, 8) else None), ("バスドラム", lambda i: DARK if i in (0, 6) else None)],
        (("3拍", "2拍"), "前の3拍に4つの音、後ろの2拍に4つの音。1マスが8分音符1つ"), "ex24-案A-5拍子")
t = Track(340)  # 1拍 = 8分音符
mk = []
for b in range(16):
    at = b * 10
    if b in (0, 2, 4):
        mk.append(at)
    put_mel(t, at, POS5, 10, heads=(0, 6))
    if b >= 2:
        r = (0, 0, -3, -7)[(b - 2) // 2 % 4]  # ド ド ラ ファ
        t.add(pluck(hz(r - 12), 5 * t.beat), at, 0.5), t.add(pluck(hz(r - 5), 3 * t.beat), at + 6, 0.45)
        for i in (3, 4, 8):
            for m in {0: (4, 7), -3: (0, 4), -7: (-3, 0)}[r]:
                t.add(pluck(hz(m), 0.9 * t.beat), at + i, 0.16)
    if b >= 4:
        for i in (0, 2, 4, 6, 8, 9):
            t.add(HAT, at + i, 0.45 if i in (0, 6) else 0.25)
        t.add(KICK, at, 0.8), t.add(KICK, at + 6, 0.65), t.add(SNARE, at + 4, 0.25), t.add(SNARE, at + 8, 0.3)
t.add(pluck(hz(0), 1.6), 160, 0.45), t.add(pluck(hz(-12), 1.6), 160, 0.5), t.add(KICK, 160, 0.8)
print("案A", [round(m * t.beat, 1) for m in mk], "終わり", round(160 * t.beat, 1))
t.save(f"{out}/ex24-案A-5拍子の音.wav")

# ---- 案B ----
U = (0.27, 0.23, 0.195, 0.165, 0.145, 0.13)
one_bar("案B　8分の11拍子(コパニツァの拍)。3小節ごとに、速くする", POS11, 11, G11,
        [("低い太鼓", lambda i: DARK if i in H11 else None), ("高い太鼓", lambda i: "#b5453c" if i not in H11 else None)],
        (("短い", "短い", "長い", "短い", "短い"), "長い拍に、ファ・ミ・レの3つの音が入る。1マスの長さは、0.27秒から0.13秒まで、6段階で短くなる"), "ex25-案B-コパニツァ")
t = Track(60)  # 秒で置く
at, mk = 0.0, []
for s, u in enumerate(U):
    mk.append(round(at, 1))
    for b in range(3):
        put_mel(t, at, POS11, 11, u, heads=H11)
        t.add(pluck(hz(-12), 11 * u), at, 0.3), t.add(pluck(hz(-5), 7 * u), at + 4 * u, 0.25)
        if s > 0:
            for i in range(11):
                t.add(FOOT if i in H11 else KAGAN, at + i * u, (0.95 if i in (0, 4) else 0.7) if i in H11 else 0.2)
        at += 11 * u
t.add(FOOT, at, 1.0), t.add(pluck(hz(12), 1.6), at, 0.48), t.add(pluck(hz(-12), 1.6), at, 0.35)
print("案B", mk, "終わり", round(at, 1))
t.save(f"{out}/ex25-案B-コパニツァの音.wav")

# ---- 案C、案C2 ----
K4, K5 = (0, 3, 4), (0, 6, 7)  # 足の型。C は8分音符8つの中、C2 は10個の中
HATROW, SNROW = ("ハイハット(手)", lambda i: GRAY if i % 2 == 0 else None), ("スネア(手)", lambda i: "#b5453c" if i % 8 in (2, 6) else None)
twenty("案C　旋律は5拍でひと回り、ドラムは4分の4拍子", [HATROW, SNROW, ("バスドラム(足)", lambda i: DARK if i % 8 in K4 else None)],
       "手と足は、4拍でひと回り。旋律だけが、5拍でひと回り。20拍(5小節)でそろう", "ex26-案C-旋律だけ5拍")
twenty("案C2　手は4分の4拍子、足は旋律と同じ5拍でひと回り", [HATROW, SNROW, ("バスドラム(足)", lambda i: (GREEN if i // 10 % 2 == 0 else ORANGE) if i % 10 in K5 else None)],
       "手だけが、4拍でひと回り。足と旋律は、5拍でひと回り。20拍(5小節)でそろう", "ex27-案C2-足も5拍")
for lab, name, feet, n in (("案C", "ex26-案C-旋律だけ5拍の音", K4, 8), ("案C2", "ex27-案C2-足も5拍の音", K5, 10)):
    t = Track(300)
    for r in range(16):
        put_mel(t, r * 10, POS5, 10)
    for i in range(160):
        c2 = lab == "案C2"
        if i >= 40 and i % 2 == 0:
            t.add(HAT, i, 0.45)
        if i >= 40 and i % 8 in (2, 6):
            t.add(SNARE, i, 0.65)
        if (i >= 40 or c2) and i % n in feet:
            t.add(KICK, i, 1.0 if i % n == 0 else 0.75)
    for i in range(0, 161, 40):
        t.add(CHIME, i, 0.38)
    t.add(KICK, 160, 1.0), t.add(pluck(hz(12), 1.6), 160, 0.48)
    print(lab, "そろう", [round(i * t.beat, 1) for i in range(0, 161, 40)])
    t.save(f"{out}/{name}.wav")
