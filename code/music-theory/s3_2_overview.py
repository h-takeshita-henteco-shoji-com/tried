"""段階3-2(#211)の冒頭に置く全体図。段階3の9回の中で、この回がどこにあり、何を学ぶかを1枚で示す。

ex00-全体図: 上 = 段階1・2(音の高さ)と段階3(時間)、中 = 段階3の9回と今回の位置、下 = 今回の中身
使い方: python s3_2_overview.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
DARK, RED, GRAY, PALE = "#4a7fd6", "#d00000", "#cccccc", "#eef3fb"

fig, ax = plt.subplots(figsize=(15, 8.6))


def box(x, y, w, h, text, face="white", edge="#888", fs=11, color="#000", lw=1.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", facecolor=face, edgecolor=edge, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.5)


box(0.1, 9.0, 6.6, 0.8, "段階1・2　どの高さの音を使うか(学び終えた段階)", fs=13, color="#555")
box(7.9, 9.0, 7.9, 0.8, "段階3　時間をどう区切るか = いつ鳴らし、どこを強めるか", face=PALE, edge=DARK, fs=14, lw=2.5)
ax.annotate("", xy=(7.8, 9.4), xytext=(6.8, 9.4), arrowprops=dict(arrowstyle="->", lw=2, color="#555"))

GROUPS = [("拍の上で、強さや位置をずらす", ["シンコペーション\n一時的にずらす", "バックビート\n弱い拍の強調を\n曲の土台にする", "スウィング\n8分音符を\n不揃いにする", "16ビート\n細かく刻む", "拍からずらす\nわずかに早く、\n遅く"]),
          ("拍のまとめ方を変える", ["ターラ\n長い周期で\n数える", "ポリリズム\n違う刻みを\n同時に", "変拍子\n5拍や7拍で\n数える"]),
          ("拍をなくす", ["拍のない時間\n間で作る"])]
x, w = 0.1, 1.62
for title, eps in GROUPS:
    gw = len(eps) * (w + 0.14) - 0.14
    ax.text(x + gw / 2, 8.12, title, ha="center", fontsize=12, color=DARK, fontweight="bold")
    ax.plot([x, x + gw], [7.92, 7.92], color=DARK, lw=2)
    for e in eps:
        now = e.startswith("バックビート")
        box(x + 0.03, 6.2, w - 0.06, 1.45, e, face="#fff0f0" if now else "white", edge=RED if now else "#999", fs=9.5, lw=3 if now else 1.2)
        if now:
            nx = x + w / 2
            ax.text(nx, 5.8, "今回", ha="center", fontsize=13, color=RED, fontweight="bold")
        x += w + 0.14
ax.annotate("", xy=(nx, 5.1), xytext=(nx, 5.65), arrowprops=dict(arrowstyle="->", lw=2.5, color=RED))

ax.add_patch(FancyBboxPatch((0.1, 0.1), 15.7, 4.85, boxstyle="round,pad=0.05", facecolor="#fffafa", edgecolor=RED, lw=2.5))
ax.text(0.5, 4.4, "今回　弱い拍の強調を、曲の土台にする", fontsize=16, color=RED, fontweight="bold")
for b in range(2):
    for p in range(4):
        cx = 3.0 + (b * 4 + p) * 1.55
        ax.text(cx + 0.775, 3.75, str(p + 1), ha="center", fontsize=13, color="#444")
        for yy, on, c in ((2.75, p % 2 == 0, DARK), (1.75, p % 2 == 1, RED)):
            ax.add_patch(Rectangle((cx, yy), 1.55, 0.75, facecolor=c if on else "white", edgecolor=GRAY))
    ax.plot([3.0 + b * 6.2] * 2, [1.65, 3.6], color="#000", lw=2)
ax.plot([15.4] * 2, [1.65, 3.6], color="#000", lw=2)
ax.text(2.85, 3.12, "強い拍を支える\nバスドラム", ha="right", va="center", fontsize=11, color=DARK)
ax.text(2.85, 2.12, "弱い拍を強調する\nスネア", ha="right", va="center", fontsize=11, color=RED)
ax.text(9.2, 0.85, "同じ形を、曲の始めから終わりまでくり返す。ほかの楽器や歌は、この形に合わせる", ha="center", fontsize=13)
ax.set_xlim(-0.1, 16.1)
ax.set_ylim(-0.1, 10.1)
ax.axis("off")
fig.savefig(f"{out}/ex00-全体図.png", dpi=140, bbox_inches="tight")
