"""段階1-1(#196): 倍音が整数倍に並ぶ理由を、物理と数学の図で見る。

ex11-弦と管の振動: 両端を留めた弦、両端が開いた管、片側が閉じた管で、低い順に3つの振動の形を描く。
     弦は弦の変位、管は空気の動き(変位)の大きさの形。開いた端は動きが最大、閉じた端は動かない
ex12-フーリエ級数で波を作る: 正弦波を整数倍で足していくと、矩形波(奇数倍だけ)とのこぎり波(すべて)に近づく
ex13-偶数倍音が消える理由: 矩形波に k倍音の正弦波を掛けた積。面積の合計がその倍音の大きさ。
     k=3 は前半と後半の面積が同じ向きに足され、k=2 は打ち消し合って0になる
ex14-ピアノの倍音のずれ: 理想の弦(整数倍)と、硬い弦 f_n = n·F0·√(1+B·n²) の倍音の位置。基音をそろえて描く。
     見やすくするため B=0.001 と大きめにした(実際のピアノの値ではない)

使い方: python s1_1_physics_figures.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
BLUE, ORANGE, RED, GRAY = "#1f5fbf", "#e07b00", "#d00000", "#888888"
x = np.linspace(0, 1, 400)

# ex11
fig, axes = plt.subplots(3, 3, figsize=(12, 7.5), sharex=True, sharey=True)
cols = [("両端を留めた弦", lambda n: np.sin(n * np.pi * x), [1, 2, 3], "f = 1, 2, 3 倍"),
        ("両端が開いた管(フルート)", lambda n: np.cos(n * np.pi * x), [1, 2, 3], "f = 1, 2, 3 倍"),
        ("片側が閉じた管(クラリネット)\n左が閉じた端、右が開いた端", lambda n: np.sin(n * np.pi * x / 2), [1, 3, 5], "f = 1, 3, 5 倍")]
for c, (title, shape, ns, _) in enumerate(cols):
    for r, n in enumerate(ns):
        ax = axes[r][c]
        y = shape(n)
        ax.plot(x, y, color=BLUE, lw=2)
        ax.plot(x, -y, color=BLUE, lw=1, ls="--")
        ax.axhline(0, color=GRAY, lw=0.5)
        ax.set_yticks([])
        ax.set_xticks([0, 1], ["端", "端"])
        ax.set_ylabel(f"{n}倍音", fontsize=12, color=RED, rotation=0, labelpad=28) if c == 0 or True else None
        if r == 0:
            ax.set_title(title, fontsize=12)
    if c == 0:
        for r in range(3):
            axes[r][0].plot([0, 1], [0, 0], "ks", ms=8)
    if c == 2:
        for r in range(3):
            axes[r][2].plot([0], [0], "ks", ms=8)
fig.suptitle("両端の条件に合う振動の形だけが残る(黒い四角＝動かない端。実線と破線の間で揺れる)", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(f"{out}/ex11-弦と管の振動.png", dpi=120)
plt.close(fig)

# ex12
t = np.linspace(0, 2, 1000)  # 2周期
fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
for ax, (title, ks, amp, ideal) in zip(axes, [
        ("矩形波: 奇数倍音だけを 1/k の大きさで足す", [1, 3, 5, 15], lambda k: 4 / np.pi / k if k % 2 else 0,
         np.sign(np.sin(2 * np.pi * t))),
        ("のこぎり波: すべての倍音を 1/k の大きさで足す", [1, 2, 3, 15], lambda k: 2 / np.pi * (-1) ** (k + 1) / k,
         2 * ((t + 0.5) % 1) - 1)]):
    ax.plot(t, ideal, color=GRAY, lw=3, alpha=0.5, label="目標の波")
    colors = ["#9db8e6", "#5a8bd6", BLUE, RED]
    for kmax, col in zip(ks, colors):
        y = sum(amp(k) * np.sin(2 * np.pi * k * t) for k in range(1, kmax + 1))
        ax.plot(t, y, color=col, lw=1.6, label=f"{kmax}倍音まで")
    ax.set_title(title, loc="left", fontsize=12)
    ax.legend(loc="upper right", fontsize=9, ncol=5)
    ax.set_yticks([])
    ax.set_ylim(-1.6, 1.9)
axes[-1].set_xlabel("時間(1 が1周期)")
fig.suptitle("くり返す波は、整数倍の正弦波を足して作れる(フーリエ級数)", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(f"{out}/ex12-フーリエ級数で波を作る.png", dpi=120)
plt.close(fig)

# ex13
t = np.linspace(0, 1, 1000)
sq = np.sign(np.sin(2 * np.pi * t))
fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
for ax, k in zip(axes, [3, 2]):
    s = np.sin(2 * np.pi * k * t)
    prod = sq * s
    ax.plot(t, sq, color=GRAY, lw=1.5, label="矩形波")
    ax.plot(t, s, color=ORANGE, lw=1.5, label=f"{k}倍音の正弦波")
    ax.fill_between(t, prod, 0, where=prod > 0, color=BLUE, alpha=0.35, label="積が正(＋の面積)")
    ax.fill_between(t, prod, 0, where=prod < 0, color=RED, alpha=0.35, label="積が負(−の面積)")
    ax.axvline(0.5, color="black", lw=0.8, ls=":")
    total = np.trapezoid(prod, t)
    ax.set_title(f"{k}倍音({'奇数' if k % 2 else '偶数'}): 面積の合計 = {abs(total) if abs(total) < 1e-9 else total:.2f}"
                 + ("　前半と後半が同じ向きに足される" if k % 2 else "　前半と後半が打ち消し合う"), loc="left", fontsize=12)
    ax.legend(loc="upper right", fontsize=9, ncol=4)
    ax.set_yticks([])
    ax.set_ylim(-1.3, 1.8)
axes[-1].set_xlabel("時間(1 が1周期。点線が半周期)")
fig.suptitle("矩形波に k倍音を掛けた積の面積が、その倍音の大きさになる", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(f"{out}/ex13-偶数倍音が消える理由.png", dpi=120)
plt.close(fig)

# ex14
B, N = 0.001, 12
n = np.arange(1, N + 1)
ideal = n
stiff = n * np.sqrt(1 + B * n ** 2) / np.sqrt(1 + B)  # 基音をそろえ、基音の整数倍からのずれを見る
fig, ax = plt.subplots(figsize=(11, 3.8))
ax.vlines(ideal, 0, 1, color=BLUE, lw=2, label="理想の弦(ちょうど整数倍)")
ax.vlines(stiff, -1, 0, color=ORANGE, lw=2, label="硬い弦(少しずつ高くなる)")
for i in [2, 6, 12]:
    cents = 1200 * np.log2(stiff[i - 1] / ideal[i - 1])
    ax.annotate(f"{i}倍音\n+{cents:.0f}セント", (stiff[i - 1], -1), xytext=(stiff[i - 1], -1.55), ha="center", fontsize=10)
ax.axhline(0, color=GRAY, lw=0.5)
ax.set_xticks(range(1, N + 2))
ax.set_yticks([])
ax.set_ylim(-1.9, 1.5)
ax.set_xlabel("実際の基音の何倍の周波数か")
ax.legend(loc="upper left", fontsize=10, ncol=2)
ax.set_title("ピアノの弦は硬さのため、高い倍音ほど整数倍より高くなる(B=0.001 で誇張した図)", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex14-ピアノの倍音のずれ.png", dpi=120)
print("ok")
