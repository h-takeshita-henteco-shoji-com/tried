"""段階3-4(#213)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)に、16ビートのドラムを付ける。

4/4拍子、四分音符 = 100。モチーフは8分音符8つで1小節。4小節(元、元、4度上に移した形、元)を2回くり返し、最後にドをのばす。
和音は1小節に1つで、元の小節が C7、4度上の小節が F7(Claude が付けた)。旋律、和音、ベースは8分音符の場所だけで鳴り、全案で同じ。ドラムだけを変える。
元の形 ドラムなし
案A 16ビートで通す: ハイハットが16か所を刻み、2・4拍目のスネアの間を、ゴーストノートで埋める
案B 刻みを途中で細かくする: 前半4小節は8ビート、後半4小節は案Aの16ビート
案C ドラムだけの2小節を入れる: 案Aと同じドラムで、5・6小節目は旋律、和音、ベースが休む(代表曲の、ドラムだけの部分にならう)
ドラムの配置は、代表曲とは変えてある。
完成 案Bに、ハイハットの開閉を足す(ユーザーの指示): 16ビートの小節では、2拍目と4拍目の裏で開き、次の16分音符で閉じる。
  4小節目の最後の裏でも開き、5小節目の頭で閉じて、刻みの変わり目を知らせる
  ゴーストノートは外し、後半4小節の旋律を、スウィングの比 1.3:1 でずらす(ユーザーの指示)。ずらすのは、3番目の音(2拍目の頭。元の小節では「ファ」)だけ。約39ミリ秒遅らせ、2番目と3番目の音の長さを 1.3:1 にする。ほかの音とドラムは均等のまま
ex14-モチーフの楽譜、ex15-3つの案(図)、ex16-3つの案の音(元の形 → 案A → 案B → 案C)、ex17-完成の形(図)、ex18-完成の音。12平均律
使い方: python s3_4_motif.py <出力フォルダ>
"""
import sys

from matplotlib.patches import Rectangle
from music21 import clef, harmony, meter, note, stream

from drums import CLOSE_HAT, HAT, KICK, SNARE, Track, hz, open_until, pluck
from score import export
from stage3_overview import DARK, GRAY, RED, plt

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ORANGE, GREEN = "#e08a00", "#2f8f4e"
MOTIF = [0, 7, 5, 4, 2, 5, 4, 7]
UP = [0, 0, 5, 0] * 2
K16, K8, S, G = [0, 3, 10], [0, 8, 10], [4, 12], [5, 9, 15]
BASS = {0: 0, 6: 7, 8: 0, 14: 10}   # 16分音符の位置: 根音からの半音
STAB = {0: 0.13, 6: 0.07, 14: 0.07}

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
print([str(p).split("/")[-1] for p in export(s, f"{out}/ex14-モチーフの楽譜", title="モチーフに16ビートを付ける")])

# ---- 図 ----
fig, (ax, bx) = plt.subplots(2, 1, figsize=(14, 11.5), height_ratios=(2.1, 1.2))
for y0, title, hat, kick, ghost in ((4.0, "8ビート　ハイハットは1拍に2つ", range(0, 16, 2), K8, []), (0, "16ビート　ハイハットは1拍に4つ。スネアの間に、ごく小さい音を足す", range(16), K16, G)):
    ax.text(0, y0 + 3.35, title, fontsize=13, fontweight="bold")
    for r, (lab, hits, c) in enumerate((("ハイハット", hat, ORANGE), ("スネア", S, RED), ("バスドラム", kick, DARK))):
        y = y0 + 2.1 - r * 0.85
        ax.text(-0.2, y + 0.32, lab, ha="right", va="center", fontsize=12)
        for i in range(16):
            on, gh = i in hits, lab == "スネア" and i in ghost
            ax.add_patch(Rectangle((i + 0.04, y), 0.92, 0.65, facecolor=c if on else "white", edgecolor=GRAY))
            if gh:
                ax.add_patch(Rectangle((i + 0.04, y), 0.92, 0.2, facecolor="#e88a8a"))
    for b in range(5):
        ax.plot([b * 4] * 2, [y0 + 0.3, y0 + 2.85], color="#000", lw=1.8 if b in (0, 4) else 1)
        if b < 4:
            ax.text(b * 4 + 0.08, y0 + 2.92, str(b + 1), fontsize=12, color="#444")
ax.text(0, -0.1, "スネアの低い四角は、ゴーストノート", fontsize=11, color="#555")
ax.set_xlim(-1.9, 16.1)
ax.set_ylim(-0.3, 7.7)
ax.axis("off")
PLANS = [("案A　16ビートで通す", ["16"] * 8, []), ("案B　刻みを途中で細かくする", ["8"] * 4 + ["16"] * 4, []), ("案C　ドラムだけの2小節を入れる", ["16"] * 8, [4, 5])]
for r, (name, dr, rest) in enumerate(PLANS):
    y = 3.2 - r * 1.5
    bx.text(0, y + 1.02, name, fontsize=13, fontweight="bold")
    for i in range(8):
        bx.add_patch(Rectangle((i * 2 + 0.04, y + 0.45), 1.92, 0.4, facecolor="white" if i in rest else GREEN, edgecolor=GRAY))
        bx.text(i * 2 + 1, y + 0.65, "休む" if i in rest else "旋律", ha="center", va="center", fontsize=10.5, color="#444" if i in rest else "white")
        bx.add_patch(Rectangle((i * 2 + 0.04, y), 1.92, 0.4, facecolor=ORANGE if dr[i] == "16" else "#f3cf94", edgecolor=GRAY))
        bx.text(i * 2 + 1, y + 0.2, dr[i] + "ビート", ha="center", va="center", fontsize=10.5, color="white" if dr[i] == "16" else "#333")
for i in range(8):
    bx.text(i * 2 + 1, -0.25, f"{i + 1}小節目", ha="center", fontsize=10.5, color="#555")
bx.set_xlim(-1.9, 16.1)
bx.set_ylim(-0.4, 4.6)
bx.axis("off")
fig.savefig(f"{out}/ex15-3つの案.png", dpi=140, bbox_inches="tight")

# ---- 音 ----


def band(t, at, up, pos=None):
    """1小節分の、旋律、ベース、和音(3つの案では同じ)。pos は、旋律をずらすときの16分音符の位置"""
    pos = pos or list(range(0, 16, 2))
    for m, a, b in zip(MOTIF, pos, pos[1:] + [16]):
        t.add(pluck(hz(m + up), (b - a) / 4 * t.beat - 0.04), at + a / 4, 0.5)
    for i, n in BASS.items():
        t.add(pluck(hz(up - 24 + n), 0.3 if i in (0, 8) else 0.15), at + i / 4, 0.6 if i == 0 else 0.42)
    for i, g in STAB.items():
        for c in ((3, 9, 12) if up else (4, 10, 14)):  # F7 は ミ♭・ラ・ド、C7 は ミ・シ♭・レ
            t.add(pluck(hz(c), 0.08), at + i / 4, g)


def drums(t, at0, fine, opens=(), closes=(), ratio=1.0):
    """1小節分のドラム。fine は16ビートかどうか。opens で開き、closes で足で閉じる(どちらも空なら、案の形)。ratio は、16分音符2つの長さの比"""
    for i in range(16):
        at = at0 + (0.5 * ratio / (1 + ratio) - 0.25 if i % 2 else 0)  # 2つ目の16分音符を遅らせる
        if not fine and i % 2:
            continue
        if i in opens:
            t.add(open_until((0.5 if not fine else 0.25) * t.beat), at + i / 4, 0.3)
        elif i in closes:
            t.add(CLOSE_HAT, at + i / 4, 0.42)
        else:
            t.add(HAT, at + i / 4, 0.28 if i % 4 == 0 else 0.19)
        if i in (K16 if fine else K8):
            t.add(KICK, at + i / 4, 0.95 if i == 0 else 0.75)
        if i in S:
            t.add(SNARE, at + i / 4, 0.62)
        if fine and i in G:
            t.add(SNARE, at + i / 4, 0.11)


def last(t, at, drum):
    t.add(pluck(hz(0), 1.6), at, 0.5)
    t.add(pluck(hz(-24), 1.6), at, 0.55)
    if drum:
        t.add(KICK, at, 0.95)


t, at = Track(100), 0
for name, dr, rest in [("元の形", [None] * 8, [])] + PLANS:
    print(round(at * t.beat, 1), "秒", name)
    for bar, up in enumerate(UP):
        if bar not in rest:
            band(t, at, up)
        if dr[bar]:
            drums(t, at, dr[bar] == "16")
        at += 4
    last(t, at, name != "元の形")
    at += 5
t.save(f"{out}/ex16-3つの案の音.wav")

# ---- 完成(案B + ハイハットの開閉 + 旋律をずらす。ゴーストノートなし) ----
OPENS, CLOSES = [6, 14], [7, 15]
G[:] = []
R = 1.3
LATE = R / (1 + R) - 0.5  # 8分音符2つ分を R:1 に分けたときの、2つ目の遅れ(拍)
print("3番目の音", round(LATE * 600), "ミリ秒 遅れる")
LATES = [4]   # ずらす音の、元の位置(16分音符)。3番目の音


def moved(late):
    return [q + (LATE * 4 if q in late else 0) for q in range(0, 16, 2)]


def finished(t, at, late):
    for bar, up in enumerate(UP):
        band(t, at + bar * 4, up, moved(late) if bar >= 4 else None)
        if bar < 4:
            drums(t, at + bar * 4, False, opens=[14] if bar == 3 else ())
        else:
            drums(t, at + bar * 4, True, OPENS, [0] + CLOSES if bar == 4 else CLOSES)
    last(t, at + 32, True)


t = Track(100)
finished(t, 0, LATES)
t.save(f"{out}/ex18-完成の音.wav")

NAME = ["ド", "ソ", "ファ", "ミ", "レ", "ファ", "ミ", "ソ"]
PINK = "#b03a8c"
fig, ax = plt.subplots(figsize=(14, 8.6))
ax.text(0, 6.75, "後半4小節の1小節分。3番目の音だけを、39ミリ秒遅らせる", fontsize=13, fontweight="bold")
for y, lab, late in ((5.2, "元の旋律", []), (3.9, "完成の旋律", LATES)):
    ax.text(-0.2, y + 0.4, lab, ha="right", va="center", fontsize=12)
    pos = moved(late)
    for n, q, x0, x1 in zip(NAME, range(0, 16, 2), pos, pos[1:] + [16]):
        ax.add_patch(Rectangle((x0 + 0.04, y), x1 - x0 - 0.08, 0.8, facecolor=PINK if q in late else GREEN))
        ax.text((x0 + x1) / 2, y + 0.4, n, ha="center", va="center", color="white", fontsize=12)
ax.text(4 + LATE * 4 / 2 + 0.35, 4.98, "39ミリ秒", fontsize=11, color=PINK, fontweight="bold")
ax.text(1.0 + 2, 3.55, "339ミリ秒", ha="center", fontsize=10.5, color="#333")
ax.text(5.15, 3.55, "261ミリ秒", ha="center", fontsize=10.5, color="#333")
for y, lab, cells in ((2.5, "ハイハット", {**{i: (ORANGE, "") for i in range(16)}, **{i: ("#7a4fb0", "開く") for i in OPENS}, **{i: ("#444", "閉じる") for i in CLOSES}}),
                      (1.6, "スネア", {i: (RED, "") for i in S}), (0.7, "バスドラム", {i: (DARK, "") for i in K16})):
    ax.text(-0.2, y + 0.35, lab, ha="right", va="center", fontsize=12)
    for i in range(16):
        c, tx = cells.get(i, ("white", ""))
        ax.add_patch(Rectangle((i + 0.04, y), 0.92, 0.7, facecolor=c, edgecolor=GRAY if c == "white" else c))
        ax.text(i + 0.5, y + 0.35, tx, ha="center", va="center", color="white", fontsize=10.5)
for b in range(5):
    ax.plot([b * 4] * 2, [0.6, 6.2], color="#000", lw=1.8 if b in (0, 4) else 1, zorder=5)
    if b < 4:
        ax.text(b * 4 + 0.08, 6.28, str(b + 1), fontsize=12, color="#444")
ax.text(0, 0.15, "3番目の音の元の位置は、2拍目の頭(2の線)。2拍目では、スネアが先に鳴り、3番目の音がわずかに遅れて鳴る。ドラムは、均等な16分音符のまま", fontsize=11.5, color="#333")
ax.set_xlim(-2.0, 16.1)
ax.set_ylim(-0.05, 7.1)
ax.axis("off")
fig.savefig(f"{out}/ex17-完成の形.png", dpi=140, bbox_inches="tight")
