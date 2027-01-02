"""段階3-9(#218)の作曲の案: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、拍子なしで書く。

ex16/ex17 案A 間だけで作る: 音は変えず、間の長さだけを変えて2回
ex18/ex19 案B 序破急で作る: 3回。長い音と長い間 → 短く → 「ファ ミ」のくり返しが速くなり、間を置いて「ソ」
ex20/ex21 案C 2人で息を合わせる: 相手の音が小さくなった時刻を、合成した音から測って、次の人の入りを決める
一息は、途切れない1つの音として合成する(breath)。音は合成で、録音ではない
使い方: python s3_9_motif.py <出力フォルダ>
"""
import sys

import numpy as np

from shaku import blow, save
from stage3_overview import DARK, RED, plt
from tone import RATE

from matplotlib.patches import Rectangle

GREEN, ORANGE = "#2f8f4e", "#e08a00"
NAME = {0: "ド", 2: "レ", 4: "ミ", 5: "ファ", 7: "ソ"}


def breath(notes, fade=True, top=1.0):
    """[(高さ, 秒)…] を、一息で吹く。音の変わり目は30ミリ秒でなめらかにつなぐ"""
    T = sum(d for _, d in notes)
    t = np.arange(0, T, 0.004)
    cents, loud, a = np.zeros(len(t)), np.ones(len(t)), 0.0
    for k, (s, d) in enumerate(notes):
        m = (t >= a) & (t < a + d)
        cents[m] = 100 * (s - notes[0][0])
        u = t[m] - a
        if k:
            j = (t >= a) & (t < a + 0.03)
            cents[j] = np.interp(t[j], [a, a + 0.03], [100 * (notes[k - 1][0] - notes[0][0]), 100 * (s - notes[0][0])])
            loud[m] *= 1 - 0.45 * np.exp(-u / 0.035)  # 変わり目で、少し弱くする
        else:
            cents[m] += np.interp(u, [0, min(0.35, d * 0.3)], [-70, 0])
            loud[m] *= np.interp(u, [0, min(0.7, d * 0.5)], [0.35, 1])
        if k == len(notes) - 1 and fade and d > 1.2:
            p = u / d
            loud[m] *= np.interp(p, [0, 0.35, 0.75, 1], [1, 1, 0.65, 0.14])
            cents[m] += np.interp(p, [0, 0.8, 1], [0, 0, -60]) + 20 * np.sin(2 * np.pi * 4.6 * u) * np.clip((p - 0.4) / 0.3, 0, 1)
        a += d
    q = t / T
    return blow(notes[0][0], T, bend=list(zip(q, cents)), loud=list(zip(q, loud * top)))


def pluck(semi, sec, hold=5.0):
    """弦をはじく音。倍音ごとに消える速さを変える(高い倍音ほど早く消える)"""
    t = np.arange(int(RATE * sec)) / RATE
    f, y = 261.6256 * 2 ** (semi / 12), 0
    for h in range(1, 11):
        y = y + np.sin(np.pi * h * 0.22) / h * np.sin(2 * np.pi * f * h * (1 + 0.00008 * h * h) ** 0.5 * t) * np.exp(-t * (6.9 / hold) * (1 + 0.45 * (h - 1)))
    return 1.7 * y * np.minimum(1, t / 0.003) * np.minimum(1, (sec - t) / 0.08)


def quiet(x, db=-30):
    """音の大きさが、いちばん大きい所から db 下がった、最後の時刻(秒)"""
    w = int(0.05 * RATE)
    r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same"))
    return np.nonzero(r > r.max() * 10 ** (db / 20))[0][-1] / RATE


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axis("off")
    return fig, ax


def note(ax, x, y0, s, d, c, fs=12, k=0.2, narrow=1.05):
    if NAME[s] == "ファ" and d < narrow:
        fs = 9
    ax.add_patch(Rectangle((x + 0.03, y0 + s * k), max(d - 0.06, 0.05), 0.5, facecolor=c))
    if d > 0.45:
        ax.text(x + d / 2, y0 + s * k + 0.25, NAME[s], ha="center", va="center", color="white", fontsize=fs)


def gap(ax, a, b, y, h, t, fs=12.5):
    ax.add_patch(Rectangle((a, y), b - a, h, facecolor=RED, alpha=0.13))
    ax.text((a + b) / 2, y + h + 0.2, t, ha="center", va="bottom", color=RED, fontsize=fs, fontweight="bold")


def secs(ax, a, b, y, step=5):
    for s in range(int(np.ceil(a / step) * step), int(b) + 1, step):
        ax.plot([s, s], [y + 0.12, y + 0.25], color="#999", lw=1)
        ax.text(s, y, f"{s}秒", ha="center", va="top", fontsize=10.5, color="#777")


def done(fig, ax, xl, yl, out, name):
    ax.set_xlim(*xl), ax.set_ylim(*yl)
    fig.savefig(f"{out}/{name}.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plan_a(out):
    br = [[(0, 1.6), (7, 4.0)], [(5, 0.7), (4, 0.8), (2, 3.6)], [(5, 0.8), (4, 0.9), (7, 4.6)]]
    fig, ax = canvas(16, 7.4)
    ev, at = [], 0.0
    for r, gs in enumerate(((1.2, 2.4, 5.0), (2.4, 0.3, 0))):
        y, x0 = 3.9 - r * 3.7, at
        ax.text(-0.3, y + 1.0, ("1回目", "2回目")[r], ha="right", va="center", fontsize=14, fontweight="bold")
        ax.text(-0.3, y + 0.45, f"{at:.1f}秒から", ha="right", va="center", fontsize=11.5, color="#555")
        for b, g in zip(br, gs):
            ev.append((at, breath(b)))
            for s, d in b:
                note(ax, at - x0, y, s, d, GREEN, 13)
                at += d
            if g:
                gap(ax, at - x0, at - x0 + g, y - 0.1, 2.2, f"{g:g}秒")
                at += g
        print("A", r, round(x0, 1), round(at, 1))
    ax.text(-2.2, 7.0, "案A　音は、1回目も2回目も同じ。間の長さだけを変える", fontsize=16, fontweight="bold")
    ax.text(-2.2, -0.6, "緑 = 吹く音(横の長さが、音の長さ)　　赤 = 間", fontsize=13)
    done(fig, ax, (-2.3, 26.2), (-0.9, 7.5), out, "ex16-案A-間だけで作る")
    print("ex17", save(f"{out}/ex17-案A-間だけで作るの音.wav", ev))


ROLL = [max(0.6 * 0.9 ** i, 0.11) for i in range(24)]  # 急の「ファ ミ」の、1つずつの長さ
B = [("序", [([(0, 1.8), (7, 4.4)], 2.4), ([(5, 1.4), (4, 1.4), (2, 4.6)], 2.2), ([(5, 1.2), (4, 1.6), (7, 4.6)], 1.6)]),
     ("破", [([(0, 0.6), (7, 2.0)], 0.9), ([(5, 0.5), (4, 0.5), (2, 1.7)], 0.6), ([(5, 0.4), (4, 0.5), (7, 1.6)], 0.4)]),
     ("急", [([(0, 0.3), (7, 0.8)], 0.3), ([(5, 0.25), (4, 0.25), (2, 0.8)], 0.3), ([(5 if i % 2 == 0 else 4, d) for i, d in enumerate(ROLL)], 3.5), ([(7, 7.0)], 0)])]


def plan_b(out, name=("ex18-案B-序破急で作る", "ex19-案B-序破急で作るの音"), title="案B　モチーフを3回。だんだん速くなり、長い間の後に「ソ」をのばす"):
    fig, ax = canvas(18, 9.4)
    ev, at, k = [], 0.0, 0.46  # k は、図の1秒の幅
    rows = [(0, 7.9), (1, 4.5), (2, 1.1)]
    for (r, y), (lab, parts) in zip(rows, B):
        x0 = at
        ax.text(-0.7, y + 1.0, lab, ha="right", va="center", fontsize=22, fontweight="bold")
        for b, g in parts:
            ev.append((at, breath(b, top=1.0 if len(b) < 10 else 0.95)))
            for s, d in b:
                note(ax, at - x0, y, s, d, DARK if len(b) > 10 else GREEN, 12)
                at += d
            if len(b) > 10:
                ax.text(at - x0 - sum(ROLL) / 2, y + 0.35, "「ファ ミ」をくり返す\nだんだん速く", ha="center", va="center", fontsize=12, color=DARK)
            if g:
                gap(ax, at - x0, at - x0 + g, y - 0.1, 2.2, f"{g:g}秒", 12.5 if g > 0.7 else 10.5)
                at += g
        print("B", lab, round(x0, 1), round(at, 1))
        ax.text(-0.7, y + 0.15, f"{x0:.1f}秒から", ha="right", va="center", fontsize=11.5, color="#555")
    ax.text(-3.0, 11.3, title, fontsize=16.5, fontweight="bold")
    ax.text(-3.0, 0.1, "緑 = 自由な長さの音　　青 = 同じ型のくり返し　　赤 = 間。横の長さは、どの段も同じ縮尺", fontsize=13)
    done(fig, ax, (-3.1, 26.5), (-0.3, 11.8), out, name[0])
    print(name[1], save(f"{out}/{name[1]}.wav", ev))


def plan_c(out):
    fig, ax = canvas(18, 8.8)
    ev, at = [], 0.0
    PL = [(0, 7), (5, 4, 2), (5, 4)]
    SH = [[(0, 1.4), (7, 3.6)], [(5, 0.8), (4, 0.9), (2, 3.6)], [(5, 0.9), (4, 2.6)]]
    for r in (0, 1):
        x0, y = at, 4.9 - r * 4.6
        for lab, yy in (("尺八に似た音", y + 2.0), ("弦をはじく音", y)):
            ax.text(-0.3, yy + 0.75, lab, ha="right", va="center", fontsize=13)
        ax.text(-3.3, y + 3.75, f"{'1回目' if r == 0 else '2回目(役を入れ替える)'}　{x0:.1f}秒から", fontsize=13.5, fontweight="bold")
        for i in range(3):
            if (i + r) % 2 == 0:
                x = breath(SH[i])
                ev.append((at, x))
                u = at
                for s, d in SH[i]:
                    note(ax, u - x0, y + 2.0, s, d, GREEN, 12, 0.14)
                    u += d
                q = quiet(x)
            else:
                st = {2: [0, 1.3], 3: [0, 0.7, 1.5]}[len(PL[i])]
                x = np.zeros(int(RATE * 7.5))
                for j, (s, d) in enumerate(zip(PL[i], st)):
                    e = st[j + 1] - d + 0.1 if j + 1 < len(st) else 6.0
                    p = pluck(s, e, 4.6)
                    x[int(d * RATE):int(d * RATE) + len(p)] += p
                q = quiet(x)
                ev.append((at, x))
                for j, (s, d) in enumerate(zip(PL[i], st)):
                    note(ax, at - x0 + d, y, s, (st[j + 1] if j + 1 < len(st) else q) - d, ORANGE, 12, 0.14)
            at += q
            up = (i + r) % 2 == 0
            if i < 2:
                ax.annotate("", xy=(at - x0, y + (1.55 if up else 2.0)), xytext=(at - x0, y + (2.0 if up else 1.55)), arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.2))
            print("C", r, i, round(at, 2))
        gap(ax, at - x0, at - x0 + 1.2, y - 0.05, 3.5, "2人で\n息を吸う", 11.5)
        at += 1.2
        ev += [(at, breath([(7, 5.0)])), (at, pluck(7, 6.0, 4.6))]
        note(ax, at - x0, y + 2.0, 7, 5.0, GREEN, 12, 0.14), note(ax, at - x0, y, 7, 5.0, ORANGE, 12, 0.14)
        at += 5.0 + (2.0 if r == 0 else 0)
    ax.text(-3.3, 9.5, "案C　2人で、交互に受け持つ。相手の音が消えたら入り、最後の「ソ」は同時に鳴らす", fontsize=16, fontweight="bold")
    ax.text(-3.3, -0.3, "赤い矢印 = 相手の音が、ほとんど消えた時刻。次の人が入る合図になる", fontsize=13)
    done(fig, ax, (-3.4, 19.2), (-0.6, 10), out, "ex20-案C-2人で息を合わせる")
    print("ex21", save(f"{out}/ex21-案C-2人で息を合わせるの音.wav", ev))


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "out"
    plan_a(o), plan_b(o), plan_c(o)
