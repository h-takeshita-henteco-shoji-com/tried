"""段階3の回の冒頭に置く全体図(ex00)の、上半分を描く道具(#212)。s3_2_overview.py(#211)の上半分を、回の名前で切り替えられるようにした。

使い方:
    from stage3_overview import start, finish
    fig, ax = start("スウィング", "今回　1拍を、不揃いな長さに分ける")   # 赤い枠の中(x 0.1〜15.8、y 0.1〜4.1)に今回の中身を描く
    finish(fig, ax, out)
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
DARK, RED, GRAY, PALE = "#4a7fd6", "#d00000", "#cccccc", "#eef3fb"
GROUPS = [("拍の上で、強さや位置をずらす", ["シンコペーション\n一時的にずらす", "バックビート\n弱い拍の強調を\n曲の土台にする", "スウィング\n8分音符を\n不揃いにする", "16ビート\n細かく刻む", "拍からずらす\nわずかに早く、\n遅く"]),
          ("拍のまとめ方を変える", ["ターラ\n長い周期で\n数える", "ポリリズム\n違う刻みを\n同時に", "変拍子\n5拍や7拍で\n数える"]),
          ("拍をなくす", ["拍のない時間\n間で作る"])]


def box(ax, x, y, w, h, text, face="white", edge="#888", fs=11, color="#000", lw=1.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", facecolor=face, edgecolor=edge, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.5)


def start(name, title):
    fig, ax = plt.subplots(figsize=(15, 8.6))
    box(ax, 0.1, 9.0, 6.6, 0.8, "段階1・2　どの高さの音を使うか(学び終えた段階)", fs=13, color="#555")
    box(ax, 7.9, 9.0, 7.9, 0.8, "段階3　時間をどう区切るか = いつ鳴らし、どこを強めるか", face=PALE, edge=DARK, fs=14, lw=2.5)
    ax.annotate("", xy=(7.8, 9.4), xytext=(6.8, 9.4), arrowprops=dict(arrowstyle="->", lw=2, color="#555"))
    x, w, nx, done = 0.1, 1.62, None, True
    for head, eps in GROUPS:
        gw = len(eps) * (w + 0.14) - 0.14
        ax.text(x + gw / 2, 8.12, head, ha="center", fontsize=12, color=DARK, fontweight="bold")
        ax.plot([x, x + gw], [7.92, 7.92], color=DARK, lw=2)
        for e in eps:
            now = e.startswith(name)
            done = done and not now and nx is None  # 今回より前は、学び終えた回
            face = "#fff0f0" if now else "#eeeeee" if done else "white"
            box(ax, x + 0.03, 6.2, w - 0.06, 1.45, e, face=face, edge=RED if now else "#999", fs=9.5, lw=3 if now else 1.2)
            if now:
                nx = x + w / 2
            x += w + 0.14
    ax.text(nx, 5.8, "今回", ha="center", fontsize=13, color=RED, fontweight="bold")
    ax.annotate("", xy=(nx, 5.1), xytext=(nx, 5.65), arrowprops=dict(arrowstyle="->", lw=2.5, color=RED))
    ax.add_patch(FancyBboxPatch((0.1, 0.1), 15.7, 4.85, boxstyle="round,pad=0.05", facecolor="#fffafa", edgecolor=RED, lw=2.5))
    ax.text(0.5, 4.4, title, fontsize=16, color=RED, fontweight="bold")
    return fig, ax


def finish(fig, ax, out):
    ax.set_xlim(-0.1, 16.1)
    ax.set_ylim(-0.1, 10.1)
    ax.axis("off")
    fig.savefig(f"{out}/ex00-全体図.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
