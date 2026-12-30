"""段階3-5(#214)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)のドラムを、数十ミリ秒ずらして聴き比べる。

4/4拍子、四分音符 = 90。モチーフは8分音符8つで1小節。4小節(元、元、4度上に移した形、元)を2回くり返し、最後にドをのばす。
旋律、和音(C7、F7。Claude が付けた)、ハイハットは、全案で目盛りどおり。スネア、バスドラム、ベースだけをずらす。
元の形 全部が目盛りどおり
案A 楽器ごとのずれを続ける: スネア −40、バスドラム +30(1拍目は動かさない)、ベース +65 ミリ秒
案B 2小節ごとに1つずつ楽器をずらす: 目盛りどおり → スネア → バスドラム → ベース。量は案Aと同じ。前にずらした楽器は、ずれたまま
案C 均等な刻みとスウィングを同時に鳴らす: バスドラムとベースだけ 2対1 のスウィング(裏の16分音符が 56 ミリ秒遅れる)
ex14-モチーフの楽譜、ex15-3つの案(図)、ex16-3つの案の音(元の形 → 案A → 案B → 案C)。
完成は案C。ex17-完成の形(図)、ex18-完成の音。12平均律。音は合成
使い方: python s3_5_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle
from music21 import clef, harmony, meter, note, stream

from drums import HAT, KICK, SNARE, Track, hz, pluck
from score import export
from stage3_overview import DARK, GRAY, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN, BLACK = "#e08a00", "#2f8f4e", "#3a3a3a"
MOTIF = [0, 7, 5, 4, 2, 5, 4, 7]
UP = [0, 0, 5, 0] * 2
B = 90
BEAT = 60000 / B
S16 = BEAT / 4
K, S = [0, 7, 10, 15], [4, 12]
BASS = {0: (0, 0.35), 7: (-2, 0.12), 10: (0, 0.3), 15: (-2, 0.1)}  # 位置: (根音からの半音, 長さの秒)
STAB = {0: 0.13, 6: 0.07, 14: 0.07}
SE, KL, BL, SW = -40, 30, 65, BEAT / 12

ZERO = {"s": lambda i: 0, "k": lambda i: 0, "b": lambda i: 0}
SN, KI, BA = {"s": lambda i: SE}, {"k": lambda i: KL if i else 0}, {"b": lambda i: BL}
FULL = {**ZERO, **SN, **KI, **BA}
SWING = {**ZERO, "k": lambda i: SW if i % 2 else 0, "b": lambda i: SW if i % 2 else 0}
STEP = [ZERO] * 2 + [{**ZERO, **SN}] * 2 + [{**ZERO, **SN, **KI}] * 2 + [FULL] * 2
PLANS = [("元の形", [ZERO] * 8), ("案A", [FULL] * 8), ("案B", STEP), ("案C", [SWING] * 8)]

if __name__ == "__main__":
    # ---- 楽譜 ----
    s = stream.Stream()
    s.append(clef.TrebleClef())
    s.append(meter.TimeSignature("4/4"))
    for b, up in enumerate(UP):
        s.insert(b * 4, harmony.ChordSymbol("F7" if up else "C7"))
        for j, m in enumerate(MOTIF):
            n = note.Note(quarterLength=0.5)
            n.pitch.midi = 60 + m + up
            if n.pitch.name == "A#":
                n.pitch = n.pitch.getEnharmonic()
            s.insert(b * 4 + j / 2, n)
    s.insert(32, harmony.ChordSymbol("C7"))
    s.insert(32, note.Note("C4", quarterLength=4))
    print([str(p).split("/")[-1] for p in export(s, f"{out}/ex14-モチーフの楽譜", title="モチーフ(3つの案で同じ旋律)")])

    # ---- 図 ----
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(15, 9.6), height_ratios=(2.75, 1), gridspec_kw={"hspace": 0.03})
    y = 12.32
    for title, lanes in (("元の形(1小節分。旋律、和音、ハイハットは、全案でこのまま動かない)", [("旋律", range(0, 16, 2), None, GREEN), ("和音", STAB, None, "#7a4fb0"), ("ハイハット", range(16), None, ORANGE), ("スネア", S, "s", RED), ("バスドラム", K, "k", DARK), ("ベース", BASS, "b", BLACK)]),
                         ("案Aと、案Bの7・8小節目　スネア40ミリ秒早く、バスドラム30ミリ秒遅く、ベース65ミリ秒遅く", [("スネア", S, "s", RED), ("バスドラム", K, "k", DARK), ("ベース", BASS, "b", BLACK)]),
                         ("案C　バスドラムとベースだけスウィング。2つ組の、2つ目の16分音符が56ミリ秒遅れる", [("スネア", S, "s", RED), ("バスドラム", K, "k", DARK), ("ベース", BASS, "b", BLACK)])):
        d = {"元": ZERO, "案A": FULL, "案C": SWING}[title[:2] if title[0] == "案" else "元"]
        y -= 0.75
        ax.text(0, y + 0.2, title, fontsize=13, fontweight="bold")
        y0 = y + 0.05
        for lab, pos, key, c in lanes:
            y -= 0.72
            ax.text(-0.2, y + 0.27, lab, ha="right", va="center", fontsize=11.5)
            for i in pos:
                ms = d[key](i) if key else 0
                if ms:
                    ax.add_patch(Rectangle((i, y), 0.13, 0.54, fill=False, edgecolor="#999", ls=":", zorder=2))
                ax.add_patch(Rectangle((i + ms / S16, y), 0.13, 0.54, facecolor=c, zorder=3))
        for i in range(17):
            ax.plot([i] * 2, [y - 0.05, y0], color="#555" if i % 4 == 0 else "#ccc", lw=1.4 if i % 4 == 0 else 0.8, zorder=1)
    for b in range(4):
        ax.text(b * 4 + 0.05, 12.22, f"{b + 1}拍目", fontsize=11, color="#444")
    ax.text(0, y - 0.5, "点線 = 元の場所。四角の左の端が、鳴り始めの時刻", fontsize=11, color="#555")
    ax.set_xlim(-1.9, 16.2)
    ax.set_ylim(y - 0.7, 12.62)
    ax.axis("off")
    for r, (name, lab) in enumerate((("案A　ずれを、最初から最後まで続ける", ["3つともずらす"] * 8), ("案B　2小節ごとに、1つずつずらす", ["目盛りどおり"] * 2 + ["スネア"] * 2 + ["+ バスドラム"] * 2 + ["+ ベース"] * 2), ("案C　均等とスウィングを、同時に鳴らす", ["均等 + スウィング"] * 8))):
        yy = 2.6 - r * 1.15
        bx.text(0, yy + 0.58, name, fontsize=13, fontweight="bold")
        for i, t in enumerate(lab):
            f = {"目盛りどおり": "white", "スネア": "#f8dada", "+ バスドラム": "#eda0a0", "均等 + スウィング": "#cfe0f7"}.get(t, "#dd6a6a")
            bx.add_patch(Rectangle((i * 2 + 0.04, yy), 1.92, 0.48, facecolor=f, edgecolor=GRAY))
            bx.text(i * 2 + 1, yy + 0.24, t, ha="center", va="center", fontsize=9.5)
    for i in range(8):
        bx.text(i * 2 + 1, 0.02, f"{i + 1}小節目", ha="center", fontsize=10.5, color="#555")
    bx.set_xlim(-1.9, 16.2)
    bx.set_ylim(-0.1, 3.5)
    bx.axis("off")
    fig.savefig(f"{out}/ex15-3つの案.png", dpi=140, bbox_inches="tight")


# ---- 音 ----
def play(t, at0, plan):
    """8小節と最後のドを鳴らす。at0 は始まりの拍、plan は小節ごとの、楽器のずれ(ミリ秒)"""
    for bar, (up, d) in enumerate(zip(UP, plan)):
        def at(i, ms=0):
            return at0 + bar * 4 + i / 4 + ms / BEAT
        for j, m in enumerate(MOTIF):
            t.add(pluck(hz(m + up), 0.29), at(j * 2), 0.5)
        for i, g in STAB.items():
            for c in ((3, 9, 12) if up else (4, 10, 14)):  # F7 は ミ♭・ラ・ド、C7 は ミ・シ♭・レ
                t.add(pluck(hz(c), 0.08), at(i), g)
        for i in range(16):
            t.add(HAT, at(i), 0.28 if i % 4 == 0 else 0.22 if i % 2 == 0 else 0.15)
        for i in S:
            t.add(SNARE, at(i, d["s"](i)), 0.62)
        for i in K:
            t.add(KICK, at(i, d["k"](i)), 0.95 if i == 0 else 0.75)
        for i, (n, sec) in BASS.items():
            t.add(pluck(hz(up - 24 + n), sec), at(i, d["b"](i)), 0.6 if i == 0 else 0.48)
    end = at0 + 32
    t.add(pluck(hz(0), 1.6), end, 0.5)
    t.add(pluck(hz(-24), 1.6), end + plan[-1]["b"](0) / BEAT, 0.55)
    t.add(KICK, end, 0.95)


if __name__ == "__main__":
    t = Track(B)
    for k, (name, plan) in enumerate(PLANS):
        print(name, round(k * 37 * t.beat, 1), "秒から")
        play(t, 0.25 + k * 37, plan)
    t.save(f"{out}/ex16-3つの案の音.wav")

    # ---- 完成(案C) ----
    t = Track(B)
    play(t, 0.25, PLANS[3][1])
    t.save(f"{out}/ex18-完成の音.wav")

    fig, ax = plt.subplots(figsize=(14, 6.2))
    ax.add_patch(Rectangle((-1.85, 2.42), 18.0, 2.28, facecolor="#fdf3e3", zorder=0))
    ax.add_patch(Rectangle((-1.85, 0.02), 18.0, 1.55, facecolor="#e8effb", zorder=0))
    ax.text(16.1, 4.8, "均等な刻み(1対1)", ha="right", fontsize=12.5, color="#a86500", fontweight="bold")
    ax.text(16.1, -0.38, "スウィングの刻み(2対1)", ha="right", fontsize=12.5, color=DARK, fontweight="bold")
    for y, lab, pos, late, c in ((4.0, "旋律", range(0, 16, 2), 0, GREEN), (3.25, "和音", STAB, 0, "#7a4fb0"), (2.5, "ハイハット", range(16), 0, ORANGE), (1.7, "スネア", S, 0, RED), (0.9, "バスドラム", K, 1, DARK), (0.1, "ベース", BASS, 1, BLACK)):
        ax.text(-0.2, y + 0.27, lab, ha="right", va="center", fontsize=12)
        for i in pos:
            x = i + (SW / S16 if late and i % 2 else 0)
            if x != i:
                ax.add_patch(Rectangle((i, y), 0.13, 0.54, fill=False, edgecolor="#777", ls=":", zorder=2))
                if lab == "バスドラム":
                    ax.annotate("", (x, y + 0.27), (i + 0.13, y + 0.27), arrowprops=dict(arrowstyle="->", color=RED, lw=1.6), zorder=4)
                    ax.text(i - 0.12, y + 0.27, "56ミリ秒", ha="right", va="center", fontsize=11, color=RED, zorder=4)
            ax.add_patch(Rectangle((x, y), 0.13, 0.54, facecolor=c, zorder=3))
    for i in range(17):
        ax.plot([i] * 2, [0.02, 4.7], color="#555" if i % 4 == 0 else "#ccc", lw=1.4 if i % 4 == 0 else 0.8, zorder=1)
    for b in range(4):
        ax.text(b * 4 + 0.05, 4.8, f"{b + 1}拍目", fontsize=11.5, color="#444")
    ax.text(0, -0.85, "1小節分。スネアは拍の頭で鳴るので、どちらの刻みでも同じ場所になる。点線 = 均等な刻みのときの場所", fontsize=11.5)
    ax.set_xlim(-1.9, 16.2)
    ax.set_ylim(-1.05, 5.2)
    ax.axis("off")
    fig.savefig(f"{out}/ex17-完成の形.png", dpi=140, bbox_inches="tight")
