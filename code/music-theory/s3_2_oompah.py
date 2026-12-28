"""段階3-2(#211)の座学の補い: 行進曲やポルカの「ブン・チャ」と、バックビートの違い。

鳴らす位置は同じ(低い音が1と3、高い音が2と4)。違うのは、どちらを大きく鳴らすか。
ex15-ブンチャとバックビート(図。棒の高さが音の大きさ)、ex16-ブンチャとバックビートの音(ブンチャ4小節 → バックビート4小節、を2回)
和音は C | C | G7 | C。この回のために作った例で、曲の引用ではない。大きさの値は Claude が決めた
使い方: python s3_2_oompah.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from drums import KICK, SNARE, Track, hz, pluck

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
DARK, RED = "#4a7fd6", "#d00000"

fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))
for ax, (title, hs, words, note) in zip(axes, [
        ("行進曲やポルカの伴奏", [1.0, 0.45, 0.85, 0.45], ["ブン", "チャ", "ブン", "チャ"], "強い拍(1と3)の低い音が大きい。拍子の強弱のとおり"),
        ("バックビート", [0.7, 1.0, 0.6, 1.0], ["ドン", "タン", "ドン", "タン"], "弱い拍(2と4)のスネアが大きい。拍子の強弱と逆になる")]):
    for p, h in enumerate(hs):
        ax.add_patch(Rectangle((p + 0.12, 0), 0.76, h, facecolor=DARK if p % 2 == 0 else RED))
        ax.text(p + 0.5, h + 0.04, words[p], ha="center", fontsize=13)
        ax.text(p + 0.5, -0.13, str(p + 1), ha="center", fontsize=13, color="#444")
    ax.plot([0, 4], [0, 0], color="#000", lw=1.5)
    ax.text(2, 1.32, title, ha="center", fontsize=15, fontweight="bold")
    ax.text(2, -0.32, note, ha="center", fontsize=11)
    ax.set_xlim(-0.1, 4.1)
    ax.set_ylim(-0.4, 1.45)
    ax.axis("off")
fig.text(0.5, 0.0, "青 = 低い音　赤 = 高い音。棒の高さ = 音の大きさ(目安)。鳴らす位置は、どちらも同じ", ha="center", fontsize=11, color="#444")
fig.savefig(f"{out}/ex15-ブンチャとバックビート.png", dpi=140, bbox_inches="tight")

CH = [((-24, -29), (0, 4, 7)), ((-24, -29), (0, 4, 7)), ((-29, -22), (-1, 2, 5)), ((-24, -29), (0, 4, 7))]
t, at = Track(112), 0
for _ in range(2):
    for back in (False, True):
        for bass, chord in CH:
            for k in range(2):
                t.add(pluck(hz(bass[k]), 0.45), at + k * 2, 0.45 if back else 0.8)
                for s in chord:
                    t.add(pluck(hz(s), 0.18), at + k * 2 + 1, 0.16)
                if back:
                    t.add(KICK, at + k * 2, 0.5)
                    t.add(SNARE, at + k * 2 + 1, 0.8)
            at += 4
        at += 2
t.save(f"{out}/ex16-ブンチャとバックビートの音.wav")
