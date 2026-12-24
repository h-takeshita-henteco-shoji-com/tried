"""段階2-6(#209)の座学: 音楽の構造を、入れ子の箱で図にする(ex18 を、包む・包まれるの関係で描き直した)。

ex19-音楽の構造(入れ子): 上 ＝ 音の高さを決める層。音律(12音)の箱の中に音階(7音)の箱、その中に調(主音ド)の箱。
  下 ＝ 時間の中で並べる層。「ちょうちょう」16小節を、形式 ⊃ 大楽節 ⊃ 小楽節 ⊃ 動機 の入れ子の箱で表す。
  いちばん下の矢印が旋律(音の流れ全体)。小楽節の右下に、終わり方(終止)を書く
使い方: python s2_6_nested.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

fig, ax = plt.subplots(figsize=(14, 10.5))
ax.set_xlim(0, 16.6)
ax.set_ylim(0, 12.6)
ax.axis("off")


def rbox(x, y, w, h, col, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=col, edgecolor="#333", lw=lw, zorder=1))


def chip(x, y, name, inside, tonic=False):
    ax.add_patch(Rectangle((x, y), 0.95, 0.55, facecolor="white" if inside else "#f4f4f4",
                           edgecolor="#4a7fd6" if inside else "#aaa", lw=1.4 if inside else 1, zorder=3))
    ax.text(x + 0.475, y + 0.27, name, ha="center", va="center", fontsize=10, zorder=4,
            fontweight="bold" if tonic else "normal", color="#000" if inside else "#888")


# ---- 上: 音の高さを決める層 ----
ax.text(0.3, 12.25, "音の高さを決める層(どの音を使うか)", fontsize=14, fontweight="bold")
rbox(0.3, 8.35, 16.0, 3.65, "#eef4ff")
ax.text(0.5, 11.62, "音律: 1オクターブを、どの高さで区切るか   例: 12平均律(12の音)", fontsize=11)
for i, n in enumerate(["ド♯", "レ♯", "ファ♯", "ソ♯", "ラ♯"]):  # 音階に入らない5音
    chip(9.6 + i * 1.25, 11.3, n, False)
rbox(0.8, 8.55, 15.0, 2.6, "#d6e6ff")
ax.text(1.0, 10.8, "音階: 区切った音から、どの音を選ぶか   例: 長音階(7つの音)", fontsize=11)
rbox(1.2, 8.75, 2.3, 1.85, "#a9c9ff", lw=1.6)
ax.text(1.32, 10.3, "調: 主音を決める", fontsize=10)
ax.text(1.32, 9.95, "例: ハ長調", fontsize=9.5, color="#1a4fa0")
chip(1.55, 9.0, "ド", True, tonic=True)
ax.text(2.65, 9.2, "主音", fontsize=8.5, color="#d00000")
for i, n in enumerate(["レ", "ミ", "ファ", "ソ", "ラ", "シ"]):
    chip(4.0 + i * 1.25, 9.0, n, True)

# ---- 調 → 動機 ----
ax.add_patch(FancyArrowPatch((2.0, 8.7), (2.0, 7.75), arrowstyle="-|>", mutation_scale=20, color="#d00000", lw=2))
ax.text(2.2, 8.1, "調の音(ド レ ミ ファ ソ …)を材料にして、動機を作る", fontsize=10.5, color="#d00000")

# ---- 下: 時間の中で並べる層 ----
ax.text(0.3, 7.22, "時間の中で並べる層(どの順に鳴らすか)   例:「ちょうちょう」16小節", fontsize=14, fontweight="bold")
X0, BW, Y, H = 0.3, 1.0, 1.25, 5.75
rbox(X0, Y, 16 * BW, H, "#f3e6f7")
ax.text(X0 + 0.15, Y + H - 0.38, "形式: まとまりの並べ方   例: 二部形式(a a' b a')", fontsize=11)
for name, b0 in [("大楽節 A", 0), ("大楽節 B", 8)]:
    rbox(X0 + b0 * BW + 0.12, Y + 0.95, 8 * BW - 0.24, 4.3, "#d9f2d0")
    ax.text(X0 + b0 * BW + 0.27, Y + 4.85, f"{name}(8小節)＝ 前楽節 ＋ 後楽節", fontsize=10.5)
for i, (name, end) in enumerate([("a", "ソで止まる(問い)"), ("a'", "ミで落ち着く"), ("b", "ソで止まる(問い)"), ("a'", "ドで終わる(答え)")]):
    x = X0 + i * 4 * BW + 0.27
    rbox(x, Y + 1.1, 4 * BW - 0.54, 3.3, "#ffe9c2")
    ax.text(x + 0.12, Y + 4.05, f"小楽節 {name}(4小節)", fontsize=10)
    ax.text(x + 4 * BW - 0.66, Y + 1.22, end, ha="right", fontsize=9, color="#d00000")
MOTIF = ["ソミミ ファレレ", "ドレミファ ソソソ", "ソミミ ファレレ", "ドミソソ ミミミ",
         "レレレレ レミファ", "ミミミミ ミファソ", "ソミミ ファレレ", "ドミソソ ド"]
for j, m in enumerate(MOTIF):
    x, w = X0 + j * 2 * BW + 0.4, 2 * BW - 0.8
    rbox(x, Y + 1.6, w, 1.95, "#cfe3ff")
    ax.text(x + w / 2, Y + 3.15, "動機", ha="center", fontsize=9.5)
    ax.text(x + w / 2, Y + 2.85, "(2小節)", ha="center", fontsize=8, color="#555")
    for r, part in enumerate(m.split()):
        ax.text(x + w / 2, Y + 2.35 - r * 0.38, part, ha="center", fontsize=8.5, color="#1a4fa0")
ax.add_patch(FancyArrowPatch((X0 + 0.1, Y + 0.45), (X0 + 16 * BW - 0.1, Y + 0.45), arrowstyle="-|>",
                             mutation_scale=18, color="#333", lw=2))
ax.text(X0 + 8 * BW, Y + 0.6, "旋律: 動機をくり返し、変えてつなげ、終わりの形を付けた音の流れ全体(16小節)", ha="center", fontsize=10.5)
for k in range(16):
    ax.text(X0 + k * BW + 0.5, Y - 0.25, str(k + 1), ha="center", fontsize=8, color="#666")
ax.text(X0 + 8 * BW, Y - 0.6, "小節", ha="center", fontsize=9, color="#666")
ax.text(0.3, 0.2, "動機 ＝ モチーフ(同じもの)。外側の箱ほど大きなまとまり。動機2つ ＝ 小楽節、小楽節2つ ＝ 大楽節、大楽節の並べ方 ＝ 形式",
        fontsize=10.5)
fig.tight_layout()
fig.savefig(f"{out}/ex19-音楽の構造(入れ子).png", dpi=120)
plt.close(fig)
print("ok")
